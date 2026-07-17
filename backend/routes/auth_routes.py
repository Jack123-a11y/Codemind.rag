from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.user_model import User
from backend.models.auth_models import SignupRequest, LoginRequest, TokenResponse, UserResponse
from backend.services.auth_service import hash_password, verify_password
from backend.services.jwt_service import create_access_token
from backend.services.auth_dependency import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=TokenResponse)
def signup(request: SignupRequest, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(User.email == request.email).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="An account with this email already exists."
        )

    new_user = User(
        email=request.email,
        hashed_password=hash_password(request.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)  # loads the DB-generated id and created_at back onto new_user

    token = create_access_token({"sub": new_user.email, "user_id": new_user.id})

    return TokenResponse(
        access_token=token,
        user=UserResponse.model_validate(new_user)
    )


@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.email == request.email).first()

    # Deliberately the SAME error message whether the email doesn't exist
    # or the password is wrong. If these were different messages, an
    # attacker could use the difference to figure out which emails have
    # accounts on your app at all - a real information leak.
    invalid_credentials_error = HTTPException(
        status_code=401,
        detail="Incorrect email or password."
    )

    if not user:
        raise invalid_credentials_error

    if not verify_password(request.password, user.hashed_password):
        raise invalid_credentials_error

    token = create_access_token({"sub": user.email, "user_id": user.id})

    return TokenResponse(
        access_token=token,
        user=UserResponse.model_validate(user)
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """
    A simple 'who am I' endpoint - useful for the frontend to check on
    page load whether a stored token is still valid, and to display the
    logged-in user's email without decoding the JWT client-side.
    """
    return UserResponse.model_validate(current_user)
