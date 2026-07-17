import os
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from dotenv import load_dotenv

load_dotenv()

# CRITICAL: this must be a long, random, secret value - never hardcoded,
# never committed to git. If someone learns this key, they can forge
# valid tokens for ANY user, including ones that don't exist. Generate
# one with: python -c "import secrets; print(secrets.token_hex(32))"
# and put it in your .env as JWT_SECRET_KEY=<that value>.
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours


def create_access_token(data: dict):
    """
    'data' typically contains the user's email/id - whatever the app
    needs to identify who this token belongs to on future requests,
    without hitting the database every single time just to know who's
    asking.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_access_token(token: str):
    """
    Returns the decoded payload if the token is valid and not expired,
    or None if it's invalid, tampered with, or expired. The caller (a
    route dependency, built in the next step) turns None into a 401.
    """
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        return None
