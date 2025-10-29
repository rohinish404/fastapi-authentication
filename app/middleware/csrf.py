from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from app.core.security import verify_csrf_token, create_csrf_token
from app.core.logging_config import logger
import secrets


class CSRFMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, exempt_paths: list = None):
        super().__init__(app)
        self.exempt_paths = exempt_paths or [
            "/docs",
            "/redoc",
            "/openapi.json",
            "/health",
            "/",
        ]

        self.safe_methods = {"GET", "HEAD", "OPTIONS", "TRACE"}

    async def dispatch(self, request: Request, call_next):
        if any(request.url.path.startswith(path) for path in self.exempt_paths):
            return await call_next(request)

        if request.method in self.safe_methods:
            response = await call_next(request)

            session_id = self._get_or_create_session_id(request)
            csrf_token = create_csrf_token(session_id)
            response.headers["X-CSRF-Token"] = csrf_token
            return response

        session_id = self._get_session_id(request)
        if not session_id:
            logger.warning(
                f"CSRF: No session ID for {request.method} {request.url.path}"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No session found. Please log in again.",
            )

        csrf_token = request.headers.get("X-CSRF-Token")
        if not csrf_token:
            logger.warning(
                f"CSRF: No token provided for {request.method} {request.url.path}"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="CSRF token missing"
            )

        if not verify_csrf_token(csrf_token, session_id):
            logger.warning(
                f"CSRF: Invalid token for {request.method} {request.url.path}"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Invalid CSRF token"
            )

        response = await call_next(request)

        new_csrf_token = create_csrf_token(session_id)
        response.headers["X-CSRF-Token"] = new_csrf_token

        return response

    def _get_session_id(self, request: Request) -> str:
        return request.cookies.get("session_id", "")

    def _get_or_create_session_id(self, request: Request) -> str:
        session_id = request.cookies.get("session_id")
        if not session_id:
            session_id = secrets.token_urlsafe(32)
        return session_id
