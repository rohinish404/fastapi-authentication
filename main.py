from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import auth, tasks
from app.database import engine
from app.models import Base
from app.core.config import settings
from app.core.logging_config import logger
from app.middleware import (
    SecurityHeadersMiddleware,
    MonitoringMiddleware,
    RateLimitMiddleware,
    CSRFMiddleware,
)
from app.middleware.error_handlers import register_exception_handlers

# Only create tables on startup in development
# In production, use Alembic migrations
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="A scalable REST API with authentication and role-based access control",
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Register exception handlers
register_exception_handlers(app)

# Add middleware (order matters - first added is last executed)
# 1. CORS - should be one of the first
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Security headers
app.add_middleware(SecurityHeadersMiddleware)

# 3. Rate limiting
app.add_middleware(RateLimitMiddleware)

# 4. Monitoring (for logging)
app.add_middleware(MonitoringMiddleware)

# 5. CSRF protection (exempt login/signup/logout paths)
app.add_middleware(
    CSRFMiddleware,
    exempt_paths=[
        "/docs",
        "/redoc",
        "/openapi.json",
        "/health",
        "/",
        f"{settings.API_PREFIX}/auth/login",
        f"{settings.API_PREFIX}/auth/signup",
        f"{settings.API_PREFIX}/auth/signup/admin",
        f"{settings.API_PREFIX}/auth/logout",
    ],
)

# Include routers
app.include_router(
    auth.router, prefix=f"{settings.API_PREFIX}/auth", tags=["Authentication"]
)
app.include_router(tasks.router, prefix=f"{settings.API_PREFIX}/tasks", tags=["Tasks"])

logger.info(f"Application started: {settings.PROJECT_NAME} v{settings.VERSION}")


@app.get("/")
def read_root():
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "version": settings.VERSION,
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health")
def health_check():
    logger.debug("Health check requested")
    return {"status": "healthy", "version": settings.VERSION}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
