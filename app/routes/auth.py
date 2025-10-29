from fastapi import APIRouter, Body, Depends, FastAPI, status, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from app.deps import RefreshTokenBearer, get_current_user
from app.schemas import (
    TokenSchema,
    UserOut,
    UserAuth,
    Token,
    RefreshTokenRequest,
    PromoteUserRequest,
)
from app.core.security import (
    decode_token,
    get_hashed_password,
    verify_password,
    create_access_token,
)
from app.core.config import settings
from app.core.logging_config import logger
from app.models import User
from sqlalchemy.orm import Session
from app.database import get_db
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from fastapi.responses import JSONResponse
import secrets

router = APIRouter(tags=["Authentication"])


@router.post(
    "/signup",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
def signup(user: UserAuth, db: Session = Depends(get_db)):
    try:
        if db.query(User).filter(User.username == user.username).first():
            logger.warning(f"Signup attempt with existing username: {user.username}")
            raise HTTPException(status_code=400, detail="Username already registered")

        if db.query(User).filter(User.email == user.email).first():
            logger.warning(f"Signup attempt with existing email: {user.email}")
            raise HTTPException(status_code=400, detail="Email already registered")

        hashed_password = get_hashed_password(user.password)
        new_user = User(
            username=user.username, email=user.email, hashed_password=hashed_password
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        logger.info(f"New user registered: {user.username} (ID: {new_user.id})")
        return new_user

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during signup: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed. Please try again.",
        )


@router.post(
    "/login", summary="Login and get access tokens", response_model=TokenSchema
)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
):
    try:
        user = db.query(User).filter(User.username == form_data.username).first()

        if not user:
            logger.warning(f"Login attempt for non-existent user: {form_data.username}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
            )

        if not verify_password(form_data.password, user.hashed_password):
            logger.warning(f"Failed login attempt for user: {form_data.username}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
            )

        user_data = {"email": user.email, "user_id": user.id, "role": user.role.value}

        access_token = create_access_token(user_data=user_data)
        refresh_token = create_access_token(
            user_data=user_data,
            refresh=True,
            expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        )

        session_id = secrets.token_urlsafe(32)

        response = JSONResponse(
            content={
                "message": "Login successful!",
                "user": {
                    "email": user.email,
                    "id": str(user.id),
                    "username": user.username,
                    "role": user.role.value,
                },
            }
        )

        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            secure=settings.COOKIE_SECURE,
            samesite=settings.COOKIE_SAMESITE,
            max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            path="/",
        )

        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=settings.COOKIE_SECURE,
            samesite=settings.COOKIE_SAMESITE,
            max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
            path="/",
        )

        response.set_cookie(
            key="session_id",
            value=session_id,
            httponly=True,
            secure=settings.COOKIE_SECURE,
            samesite=settings.COOKIE_SAMESITE,
            max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
            path="/",
        )

        logger.info(f"User logged in successfully: {user.username} (ID: {user.id})")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during login: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed. Please try again.",
        )


@router.post("/logout", summary="Logout and clear authentication cookies")
async def logout():
    response = JSONResponse(content={"message": "Logged out successfully"})

    response.delete_cookie(key="access_token", path="/")
    response.delete_cookie(key="refresh_token", path="/")
    response.delete_cookie(key="session_id", path="/")

    logger.info("User logged out, cookies cleared")
    return response


@router.get(
    "/me", summary="Get details of currently logged in user", response_model=UserOut
)
async def get_me(
    current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)
):
    try:
        user = db.query(User).filter(User.id == current_user["user_id"]).first()
        if not user:
            logger.warning(f"User not found in /me endpoint: {current_user['user_id']}")
            raise HTTPException(status_code=404, detail="User not found")

        logger.debug(f"User profile accessed: {user.username}")
        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in /me endpoint: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve user information",
        )


@router.post("/refresh_token", summary="Get new access token using refresh token")
async def get_new_access_token(token: RefreshTokenRequest):
    try:
        token_details = decode_token(token.token, is_refresh=True)

        if not token_details:
            logger.warning("Invalid refresh token provided")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid or expired refresh token",
            )

        new_access_token = create_access_token(user_data=token_details["user"])

        logger.info(
            f"Access token refreshed for user: {token_details['user'].get('email')}"
        )

        response = JSONResponse(content={"message": "Token refreshed successfully"})

        response.set_cookie(
            key="access_token",
            value=new_access_token,
            httponly=True,
            secure=settings.COOKIE_SECURE,
            samesite=settings.COOKIE_SAMESITE,
            max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            path="/",
        )

        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error refreshing token: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to refresh token",
        )


@router.post(
    "/signup/admin",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new admin user",
)
def signup_admin(user: UserAuth, db: Session = Depends(get_db)):
    if settings.ENVIRONMENT.lower() == "production":
        logger.warning(f"Attempted admin signup in production environment blocked")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin signup is disabled in production. Please use the promote-to-admin endpoint.",
        )

    try:
        if db.query(User).filter(User.username == user.username).first():
            logger.warning(
                f"Admin signup attempt with existing username: {user.username}"
            )
            raise HTTPException(status_code=400, detail="Username already registered")

        if db.query(User).filter(User.email == user.email).first():
            logger.warning(f"Admin signup attempt with existing email: {user.email}")
            raise HTTPException(status_code=400, detail="Email already registered")

        hashed_password = get_hashed_password(user.password)
        from app.models import UserRole

        new_user = User(
            username=user.username,
            email=user.email,
            hashed_password=hashed_password,
            role=UserRole.ADMIN,
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        logger.warning(
            f"⚠️ New ADMIN user created: {user.username} (ID: {new_user.id})"
        )
        return new_user

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during admin signup: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Admin registration failed. Please try again.",
        )


@router.post(
    "/promote-to-admin",
    response_model=UserOut,
    summary="Promote a user to admin role (Admin only)",
)
def promote_to_admin(
    request: PromoteUserRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        if current_user["role"] != "admin":
            logger.warning(
                f"Non-admin user {current_user['username']} attempted to promote user"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can promote users",
            )

        user_to_promote = db.query(User).filter(User.id == request.user_id).first()

        if not user_to_promote:
            logger.warning(
                f"Promote attempt for non-existent user ID: {request.user_id}"
            )
            raise HTTPException(status_code=404, detail="User not found")

        from app.models import UserRole

        if user_to_promote.role == UserRole.ADMIN:
            raise HTTPException(status_code=400, detail="User is already an admin")

        user_to_promote.role = UserRole.ADMIN
        db.commit()
        db.refresh(user_to_promote)

        logger.info(
            f"User {user_to_promote.username} (ID: {user_to_promote.id}) "
            f"promoted to admin by {current_user['username']}"
        )
        return user_to_promote

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error promoting user to admin: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to promote user",
        )
