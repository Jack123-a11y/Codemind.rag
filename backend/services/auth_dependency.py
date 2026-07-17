from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.user_model import User
from backend.services.jwt_service import decode_access_token

# Tells FastAPI to expect an "Authorization: Bearer <token>" header on
# any route that uses this - and gives you a "Try it out" auth button in
# the /docs UI automatically, for free.
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    A FastAPI dependency - add `current_user: User = Depends(get_current_user)`
    as a parameter on ANY route, and FastAPI will run this first. If it
    raises, the route body never executes at all. If it succeeds, the
    route receives the actual logged-in User object automatically.
    """
    token = credentials.credentials
    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token."
        )

    user_id = payload.get("user_id")
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        # Token is technically valid, but the account it points to is
        # gone (e.g. deleted) - treat that as unauthenticated too.
        raise HTTPException(
            status_code=401,
            detail="User no longer exists."
        )

    return user
