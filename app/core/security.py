import bcrypt
import re
import secrets
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional
from jose import jwt, JWTError
from fastapi import HTTPException, status
from app.core.config import settings
from app.core.logging_config import logger


def get_hashed_password(password: str) -> str:
    pwd_bytes = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(pwd_bytes, salt)
    return hashed_password.decode("utf-8")


def verify_password(password: str, hashed_pass: str) -> bool:
    try:
        pwd_bytes = password.encode("utf-8")
        hashed_bytes = hashed_pass.encode("utf-8")
        return bcrypt.checkpw(pwd_bytes, hashed_bytes)
    except Exception as e:
        logger.error(f"Error verifying password: {e}")
        return False


def validate_password_strength(password: str) -> tuple[bool, str]:
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"

    if len(password) > 128:
        return False, "Password must not exceed 128 characters"

    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter"

    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter"

    if not re.search(r"\d", password):
        return False, "Password must contain at least one digit"

    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "Password must contain at least one special character"

    return True, ""


def validate_username(username: str) -> tuple[bool, str]:
    if len(username) < 3:
        return False, "Username must be at least 3 characters long"

    if len(username) > 50:
        return False, "Username must not exceed 50 characters"

    if not re.match(r"^[a-zA-Z0-9_-]+$", username):
        return (
            False,
            "Username can only contain letters, numbers, underscores, and hyphens",
        )

    return True, ""


def sanitize_input(text: str, max_length: int = 1000) -> str:
    if not text:
        return text

    text = text[:max_length]

    dangerous_patterns = [
        r"<script.*?</script>",
        r"javascript:",
        r"onerror=",
        r"onload=",
        r"onclick=",
        r"<iframe",
        r"<object",
        r"<embed",
    ]

    for pattern in dangerous_patterns:
        text = re.sub(pattern, "", text, flags=re.IGNORECASE)

    return text.strip()


def create_access_token(
    user_data: Dict, expires_delta: Optional[timedelta] = None, refresh: bool = False
) -> str:
    try:
        payload = {
            "user": user_data,
            "refresh": refresh,
            "exp": datetime.now(timezone.utc)
            + (
                expires_delta
                if expires_delta is not None
                else timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
            ),
            "iat": datetime.now(timezone.utc),
        }

        secret_key = (
            settings.JWT_REFRESH_SECRET_KEY if refresh else settings.JWT_SECRET_KEY
        )

        token = jwt.encode(payload, secret_key, algorithm=settings.JWT_ALGORITHM)
        logger.debug(
            f"Created {'refresh' if refresh else 'access'} token for user: {user_data.get('email')}"
        )
        return token

    except Exception as e:
        logger.error(f"Error creating token: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not create authentication token",
        )


def decode_token(token: str, is_refresh: bool = False) -> Optional[Dict]:
    try:
        secret_key = (
            settings.JWT_REFRESH_SECRET_KEY if is_refresh else settings.JWT_SECRET_KEY
        )

        payload = jwt.decode(token, secret_key, algorithms=[settings.JWT_ALGORITHM])

        if payload.get("refresh", False) != is_refresh:
            logger.warning("Token type mismatch")
            return None

        return payload

    except jwt.ExpiredSignatureError:
        logger.warning("Token has expired")
        return None
    except jwt.JWTClaimsError as e:
        logger.warning(f"Invalid token claims: {e}")
        return None
    except JWTError as e:
        logger.error(f"JWT decode error: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error decoding token: {e}")
        return None


def generate_csrf_token() -> str:
    return secrets.token_urlsafe(32)


def create_csrf_token(session_id: str) -> str:
    payload = {
        "session_id": session_id,
        "exp": datetime.now(timezone.utc)
        + timedelta(seconds=settings.CSRF_TOKEN_EXPIRATION),
        "iat": datetime.now(timezone.utc),
    }

    token = jwt.encode(
        payload, settings.CSRF_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
    )
    return token


def verify_csrf_token(token: str, session_id: str) -> bool:
    try:
        payload = jwt.decode(
            token, settings.CSRF_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
        )

        if payload.get("session_id") != session_id:
            logger.warning("CSRF token session mismatch")
            return False

        return True

    except jwt.ExpiredSignatureError:
        logger.warning("CSRF token has expired")
        return False
    except JWTError as e:
        logger.error(f"CSRF token validation error: {e}")
        return False
