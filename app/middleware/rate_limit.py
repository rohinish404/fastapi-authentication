from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from collections import defaultdict
from datetime import datetime, timedelta
from app.core.config import settings
from app.core.logging_config import logger
import asyncio


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)

        self.requests = defaultdict(lambda: {"count": 0, "reset_time": datetime.now()})
        self.max_requests = settings.RATE_LIMIT_PER_MINUTE
        self.window_seconds = 60

        asyncio.create_task(self._cleanup_old_entries())

    async def dispatch(self, request: Request, call_next):
        if not settings.RATE_LIMIT_ENABLED:
            return await call_next(request)

        client_ip = self._get_client_ip(request)

        if not self._check_rate_limit(client_ip):
            logger.warning(
                f"Rate limit exceeded for IP: {client_ip} on {request.url.path}"
            )
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please try again later.",
                headers={"Retry-After": "60"},
            )

        response = await call_next(request)

        limit_data = self.requests[client_ip]
        response.headers["X-RateLimit-Limit"] = str(self.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(
            max(0, self.max_requests - limit_data["count"])
        )
        response.headers["X-RateLimit-Reset"] = limit_data["reset_time"].isoformat()

        return response

    def _get_client_ip(self, request: Request) -> str:
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()

        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip

        return request.client.host if request.client else "unknown"

    def _check_rate_limit(self, client_ip: str) -> bool:
        now = datetime.now()
        limit_data = self.requests[client_ip]

        if now >= limit_data["reset_time"]:
            limit_data["count"] = 0
            limit_data["reset_time"] = now + timedelta(seconds=self.window_seconds)

        if limit_data["count"] >= self.max_requests:
            return False

        limit_data["count"] += 1
        return True

    async def _cleanup_old_entries(self):
        while True:
            await asyncio.sleep(300)
            now = datetime.now()

            cutoff = now - timedelta(hours=2)
            to_remove = [
                ip for ip, data in self.requests.items() if data["reset_time"] < cutoff
            ]
            for ip in to_remove:
                del self.requests[ip]
            if to_remove:
                logger.debug(f"Cleaned up {len(to_remove)} old rate limit entries")
