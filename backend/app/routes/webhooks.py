import json
import logging
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session
from svix.webhooks import Webhook, WebhookVerificationError
import stripe

from app.config import settings
from app.db.session import get_db
from app.models.models import User

router = APIRouter(prefix="/api/webhooks", tags=["webhooks"])
logger = logging.getLogger(__name__)

@router.post("/clerk")
async def clerk_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Handles user creation sync from Clerk.
    Verifies payload with Svix webhook secret.
    """
    body = await request.body()
    headers = request.headers

    # Extract Svix headers
    svix_id = headers.get("svix-id")
    svix_timestamp = headers.get("svix-timestamp")
    svix_signature = headers.get("svix-signature")

    # If secret is set and not a placeholder, verify the signature
    secret = settings.CLERK_WEBHOOK_SECRET
    if secret and secret != "whsec_placeholder":
        if not (svix_id and svix_timestamp and svix_signature):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing svix headers"
            )
        try:
            wh = Webhook(secret)
            payload = wh.verify(body.decode("utf-8"), headers)
        except WebhookVerificationError as err:
            logger.error(f"Clerk webhook verification failed: {err}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid signature"
            )
    else:
        # Fallback for dev mode
        logger.warning("Clerk webhook signature verification skipped (placeholder or empty secret)")
        try:
            payload = json.loads(body.decode("utf-8"))
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid JSON body"
            )

    event_type = payload.get("type")
    data = payload.get("data", {})

    if event_type == "user.created":
        clerk_id = data.get("id")
        email_addresses = data.get("email_addresses", [])
        
        # Get primary email
        email = None
        if email_addresses:
            primary_email_id = data.get("primary_email_address_id")
            for email_obj in email_addresses:
                if email_obj.get("id") == primary_email_id:
                    email = email_obj.get("email_address")
                    break
            if not email:
                email = email_addresses[0].get("email_address")

        if not clerk_id or not email:
            logger.error("Clerk payload missing critical fields")
            return Response(content="Missing user data", status_code=400)

        # Check if user already exists
        user = db.query(User).filter(User.clerk_id == clerk_id).first()
        if not user:
            user = User(clerk_id=clerk_id, email=email, plan="free")
            db.add(user)
            db.commit()
            logger.info(f"Successfully synced Clerk user {clerk_id} ({email}) to DB")
        else:
            logger.info(f"Clerk user {clerk_id} already exists in DB")

    return {"status": "success"}


@router.post("/stripe")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    """
    Handles plan status updates from Stripe.
    """
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    
    secret = settings.STRIPE_WEBHOOK_SECRET
    stripe.api_key = settings.STRIPE_API_KEY

    event = None
    if secret and secret != "whsec_placeholder":
        if not sig_header:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing stripe-signature header"
            )
        try:
            event = stripe.Webhook.construct_event(payload, sig_header, secret)
        except stripe.error.SignatureVerificationError as e:
            logger.error(f"Stripe signature verification failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid Stripe signature"
            )
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid payload"
            )
    else:
        # Fallback for dev mode
        logger.warning("Stripe webhook verification skipped (placeholder or empty secret)")
        try:
            event = json.loads(payload.decode("utf-8"))
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid JSON body"
            )

    event_type = event.get("type")
    event_data = event.get("data", {}).get("object", {})

    if event_type == "checkout.session.completed":
        # Stripe checkout session was completed.
        # Find user using client_reference_id or clerk_id from metadata
        clerk_id = event_data.get("client_reference_id") or event_data.get("metadata", {}).get("clerk_id")
        if clerk_id:
            user = db.query(User).filter(User.clerk_id == clerk_id).first()
            if user:
                user.plan = "premium"
                db.commit()
                logger.info(f"User plan upgraded to premium for Clerk user: {clerk_id}")
            else:
                logger.error(f"Stripe upgrade failed: user with clerk_id '{clerk_id}' not found in DB")
        else:
            logger.error("Stripe event missing client_reference_id or clerk_id metadata")

    elif event_type in ["customer.subscription.deleted", "customer.subscription.updated"]:
        # If subscription was canceled or downgraded
        # Stripe subscription model tracks cancelation
        if event_type == "customer.subscription.deleted":
            # Demote user plan to free
            clerk_id = event_data.get("metadata", {}).get("clerk_id")
            if clerk_id:
                user = db.query(User).filter(User.clerk_id == clerk_id).first()
                if user:
                    user.plan = "free"
                    db.commit()
                    logger.info(f"User plan demoted to free for Clerk user: {clerk_id}")

    return {"status": "success"}
