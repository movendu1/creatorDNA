from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import stripe
from app.config import settings
from app.db.session import get_db
from app.models.models import User
from app.utils.auth import get_current_user
from pydantic import BaseModel

router = APIRouter(prefix="/api/billing", tags=["billing"])

class CheckoutResponse(BaseModel):
    url: str

@router.post("/checkout", response_model=CheckoutResponse)
def create_checkout_session(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Creates a Stripe Checkout Session for upgrading to Premium.
    If Stripe API keys are placeholders, returns a mock payment success URL for sandboxed testing.
    """
    stripe.api_key = settings.STRIPE_API_KEY
    
    # If Stripe is not configured or uses placeholders, mock the flow
    if not settings.STRIPE_API_KEY or settings.STRIPE_API_KEY == "sk_test_placeholder":
        # Returns a redirect URL to dashboard that includes query parameters allowing mock upgrades
        mock_checkout_url = f"http://localhost:3000/dashboard?payment=mock_success&clerk_id={current_user.clerk_id}"
        return CheckoutResponse(url=mock_checkout_url)

    try:
        # Standard checkout session setup for subscription
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[
                {
                    "price_data": {
                        "currency": "usd",
                        "product_data": {
                            "name": "CreatorDNA AI Premium Plan",
                            "description": "Unlock infinite creator content analysis and generation",
                        },
                        "unit_amount": 2900,  # $29.00 USD
                        "recurring": {
                            "interval": "month"
                        }
                    },
                    "quantity": 1,
                }
            ],
            mode="subscription",
            success_url="http://localhost:3000/dashboard?payment=success",
            cancel_url="http://localhost:3000/pricing?payment=cancelled",
            client_reference_id=current_user.clerk_id,
            metadata={
                "clerk_id": current_user.clerk_id
            }
        )
        return CheckoutResponse(url=session.url)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Stripe error: {str(e)}"
        )
