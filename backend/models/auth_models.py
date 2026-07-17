from pydantic import BaseModel, EmailStr
from datetime import datetime


class SignupRequest(BaseModel):
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime

    class Config:
        # Lets Pydantic build this response directly from a SQLAlchemy
        # User object's attributes (user.id, user.email, ...) instead of
        # requiring a plain dict - without this, returning a User model
        # instance directly from a route would fail.
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
