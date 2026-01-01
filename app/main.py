from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import engine, Base
from app.api import auth, jobs
from app.webhooks import n8n_callback

# Import all models to ensure they're registered with SQLAlchemy
from app.models import tenant, user

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI application
app = FastAPI(
    title="AI SaaS Platform",
    description="Multi-tenant SaaS platform with AI workflow orchestration via n8n",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

from app.middlewares.tenant import TenantMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from app.core.rate_limit import limiter
from app.middlewares.audit import AuditMiddleware

# Register Rate Limiter
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Note: Middleware order matters. LIFO (Last Added, First Executed).
# We want Audit -> Tenant -> RateLimit (usually)
# Actually, Audit should be outer-most to catch everything.
# Tenant should be before API handling.
app.add_middleware(AuditMiddleware)
app.add_middleware(TenantMiddleware)


# Include API routers
app.include_router(auth.router)
app.include_router(jobs.router)
app.include_router(n8n_callback.router)

from app.api import hello
app.include_router(hello.router)


@app.get("/")
def root():
    """Root endpoint with API information"""
    return {
        "message": "AI SaaS Platform API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health"
    }


@app.get("/health")
def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "environment": settings.ENV,
        "service": "ai-saas-platform"
    }
