from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash

# Demo values for learning. Change them before putting this app online.
SECRET_KEY = "demo-secret-key-change-me-before-going-online"
USERNAME = "admin"
PASSWORD = "admin123"

ALGORITHM = "HS256"
TOKEN_MINUTES = 30

password_hash = PasswordHash.recommended()
hashed_password = password_hash.hash(PASSWORD)

security = HTTPBearer()


# Step 1: check the username and password
def authenticate_user(username: str, password: str):
    return username == USERNAME and password_hash.verify(password, hashed_password)


# Step 2: give the user a token that expires after 30 minutes
def create_token(username: str):
    expires = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_MINUTES)
    return jwt.encode({"sub": username, "exp": expires}, SECRET_KEY, ALGORITHM)


# Step 3: check the token on every protected request
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        data = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    return data["sub"]
