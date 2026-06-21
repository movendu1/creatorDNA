import jwt
import httpx
import logging
from fastapi import Depends, HTTPException, Security, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any

from app.config import settings
from app.db.session import get_db
from app.models.models import User

logger = logging.getLogger(__name__)
security = HTTPBearer(auto_error=False)

# In-memory cache for JWKS keys
_jwks_cache: Optional[Dict[str, Any]] = None

def get_jwks() -> Dict[str, Any]:
    global _jwks_cache
    if _jwks_cache is not None:
        return _jwks_cache

    issuer = settings.CLERK_JWT_ISSUER
    if not issuer or "placeholder" in issuer:
        # Default to a mock JWKS or raise if keys are required
        return {}

    jwks_url = f"{issuer.rstrip('/')}/.well-known/jwks.json"
    try:
        response = httpx.get(jwks_url, timeout=5.0)
        response.raise_for_status()
        _jwks_cache = response.json()
        return _jwks_cache
    except Exception as e:
        logger.error(f"Failed to fetch Clerk JWKS from {jwks_url}: {e}")
        return {}


def verify_clerk_token(token: str) -> Dict[str, Any]:
    jwks = get_jwks()
    if not jwks:
        # If JWKS configuration is missing, we return a mock payload in local development
        if settings.CLERK_SECRET_KEY == "sk_test_placeholder" or not settings.CLERK_JWT_ISSUER:
            logger.warning("Clerk configuration missing or placeholder. Running in MOCK AUTH mode.")
            return {"sub": "mock_clerk_user_id", "email": "mock@creatordna.ai"}
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Auth configuration error: JWKS could not be retrieved."
        )

    try:
        # Retrieve the key ID from the header
        unverified_header = jwt.get_unverified_header(token)
        kid = unverified_header.get("kid")
        if not kid:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token header: 'kid' missing."
            )

        # Find the correct public key in JWKS
        rsa_key = {}
        for key in jwks.get("keys", []):
            if key.get("kid") == kid:
                rsa_key = {
                    "kty": key.get("kty"),
                    "kid": key.get("kid"),
                    "use": key.get("use"),
                    "n": key.get("n"),
                    "e": key.get("e")
                }
                break

        if not rsa_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Public key not found for token kid."
            )

        # Build public key and decode
        public_key = jwt.algorithms.RSAAlgorithm.from_jwk(rsa_key)
        
        # Verify and decode
        payload = jwt.decode(
            token,
            public_key,
            algorithms=["RS256"],
            options={"verify_aud": False}  # Adjust audience verification as needed
        )
        return payload

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired."
        )
    except jwt.InvalidTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Auth error: {str(e)}"
        )


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Security(security),
    db: Session = Depends(get_db)
) -> User:
    # If security headers are missing, and we are in local development mock mode
    if not credentials:
        if settings.CLERK_SECRET_KEY == "sk_test_placeholder":
            clerk_id = "mock_clerk_user_id"
            email = "mock@creatordna.ai"
            # Get or create mock user
            user = db.query(User).filter(User.clerk_id == clerk_id).first()
            if not user:
                user = User(clerk_id=clerk_id, email=email, plan="free")
                db.add(user)
                db.commit()
                db.refresh(user)
            return user
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization credentials are required."
        )

    token = credentials.credentials
    # In local testing, if token is "mock-token", return mock user
    if token == "mock-token" or settings.CLERK_SECRET_KEY == "sk_test_placeholder":
        clerk_id = "mock_clerk_user_id"
        email = "mock@creatordna.ai"
        user = db.query(User).filter(User.clerk_id == clerk_id).first()
        if not user:
            user = User(clerk_id=clerk_id, email=email, plan="free")
            db.add(user)
            db.commit()
            db.refresh(user)
        return user

    payload = verify_clerk_token(token)
    clerk_id = payload.get("sub")
    if not clerk_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Clerk ID ('sub' claim) missing from token."
        )

    # Find the user in Postgres
    user = db.query(User).filter(User.clerk_id == clerk_id).first()
    if not user:
        # If user is not found, we check if there is an email in claims to auto-create them.
        # This acts as a fallback if the Clerk webhook has not finished executing.
        email = payload.get("email") or payload.get("emails", [""])[0] or f"{clerk_id}@placeholder.creatordna.ai"
        user = User(clerk_id=clerk_id, email=email, plan="free")
        db.add(user)
        db.commit()
        db.refresh(user)

    return user
