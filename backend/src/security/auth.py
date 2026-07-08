import bcrypt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from bcrypt import hashpw, checkpw

from secret import SECRET_KEY, get_secret


def _get_secret_key():
    key = get_secret(SECRET_KEY)
    if not key:
        raise RuntimeError("SECRET_KEY missing...")
    return key


# functions that are security related functions
ALGORITHM = "HS256"
security = HTTPBearer()


# hashes the password for the user
def hash_password(password: str) -> bytes:
    return hashpw(password.encode(), bcrypt.gensalt())


# compares plain password with hashed password to see if it the same, if not will return false
def verify_password(plain_password: str, hashed_password: bytes) -> bool:
    return checkpw(plain_password.encode(), hashed_password)


# creates JWT token for the user
def create_access_token(user_id: int):
    # create payload that includes user id and expiration date
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(hours=12),
    }

    # creates the actual JWT token to include the payload, secret, and HS256 algorithm
    token = jwt.encode(payload, _get_secret_key(), algorithm=ALGORITHM)

    return token


# validates if token is valid
def require_valid_token(creds=Depends(security)):
    try:
        jwt.decode(creds.credentials, _get_secret_key(), algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
