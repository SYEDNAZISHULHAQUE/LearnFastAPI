"""Login endpoint."""

from fastapi import APIRouter, HTTPException, status

from auth import authenticate_user, create_token
from schemas import LoginRequest, TokenResponse

router = APIRouter(tags=["Login"])


@router.post("/login", response_model=TokenResponse)
def login(user: LoginRequest):
    """Exchange a username and password for an access token."""
    if not authenticate_user(user.username, user.password):
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password"
        )
    return TokenResponse(access_token=create_token(user.username))
