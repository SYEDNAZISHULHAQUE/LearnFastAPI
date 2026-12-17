"""Password check and JWT access tokens."""

import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash

from config import settings

ALGORITHM = "HS256"

password_hash = PasswordHash.recommended()
admin_password_hash = password_hash.hash(settings.admin_password)

bearer_scheme = HTTPBearer()


def authenticate_user(username: str, password: str) -> bool:
    # Check both every time, so response time doesn't reveal a valid username.
    username_ok = secrets.compare_digest(
        username.encode(), settings.admin_username.encode()
    )
    password_ok = password_hash.verify(password, admin_password_hash)
    return username_ok and password_ok


def create_token(username: str) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.token_minutes)
    return jwt.encode(
        {"sub": username, "exp": expires}, settings.secret_key, algorithm=ALGORITHM
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> str:
    invalid_token = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.secret_key,
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
    except jwt.InvalidTokenError:
        raise invalid_token

    if payload["sub"] != settings.admin_username:
        raise invalid_token
    return payload["sub"]
