from typing import Union, Any, Optional
from datetime import datetime
from fastapi import Depends, HTTPException, status, Request, Cookie
from fastapi.security.http import HTTPAuthorizationCredentials
from fastapi.security import OAuth2AuthorizationCodeBearer, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from fastapi.security import HTTPBearer
from app.models import User
from app.core.security import decode_token
from app.core.config import settings
from app.core.logging_config import logger
from jose import jwt
from pydantic import ValidationError
from app.schemas.user import TokenPayload
from app.database import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


class TokenBearer(HTTPBearer):
    def __init__(self, auto_error=True):
        super().__init__(auto_error=auto_error)

    async def __call__(
        self, request: Request, access_token: Optional[str] = Cookie(None)
    ) -> dict | None:
        token = None

        if access_token:
            token = access_token
            logger.debug("Token retrieved from httpOnly cookie")
        else:
            try:
                creds = await super().__call__(request)
                if creds:
                    token = creds.credentials
                    logger.debug("Token retrieved from Authorization header")
            except:
                pass

        if not token:
            logger.warning("No authentication token found in cookies or headers")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
            )

        token_data = decode_token(token)

        if not self.token_valid(token):
            logger.warning("Invalid or expired token")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Invalid or expired token"
            )

        self.verify_token_data(token_data)

        return token_data

    def token_valid(self, token: str) -> bool:
        token_data = decode_token(token)
        return token_data is not None

    def verify_token_data(self, token_data):
        raise NotImplementedError("Please Override this method in child classes")


class AccessTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and token_data["refresh"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Please provide an access token",
            )


class RefreshTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and not token_data["refresh"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Please provide a refresh token",
            )


async def get_current_user(
    token_data: dict = Depends(AccessTokenBearer()), db: Session = Depends(get_db)
):
    try:
        user = db.query(User).filter(User.email == token_data["user"]["email"]).first()

        if user is None:
            logger.warning(f"User not found for email: {token_data['user']['email']}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
            )

        return {
            "username": user.username,
            "user_id": user.id,
            "email": user.email,
            "role": user.role.value,
        }
    except Exception as e:
        logger.error(f"Error in get_current_user: {e}")
        raise


async def get_current_admin(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this resource",
        )
    return current_user
