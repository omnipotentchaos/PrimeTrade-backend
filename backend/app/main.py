"""
PrimeTrade Backend - FastAPI Application Entry Point

Initialises the app, mounts routers, configures CORS & middleware,
and creates database tables on startup.
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from app.config import get_settings
from app.database import engine, Base
from app.api.v1.router import router as v1_router

# Import all models so SQLAlchemy registers them
from app.models import User, Task  # noqa: F401

settings = get_settings()

# ── Logging ──────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s │ %(levelname)-8s │ %(name)s │ %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("primetrade")


# ── Lifespan ─────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup."""
    logger.info("Creating database tables …")
    Base.metadata.create_all(bind=engine)
    logger.info("PrimeTrade API is ready  🚀")
    yield
    logger.info("Shutting down …")


# ── App ──────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "**PrimeTrade Task Manager API** — A scalable REST API with JWT authentication, "
        "role-based access control, and full CRUD operations for task management.\n\n"
        "### Features\n"
        "- 🔐 JWT Authentication with bcrypt password hashing\n"
        "- 👥 Role-based access (User / Admin)\n"
        "- ✅ Task CRUD with pagination, filtering & search\n"
        "- 🛡️ Input validation & sanitization\n"
        "- 📚 Auto-generated Swagger documentation\n"
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── CORS ─────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8080",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Global Exception Handlers ───────────────────────────────────
@app.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    """Return 422 with structured validation error details."""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "errors": exc.errors(),
        },
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Catch-all handler — never leak stack traces in production."""
    logger.exception(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )


# ── Mount Routers ────────────────────────────────────────────────
app.include_router(v1_router)


# ── Health Check ─────────────────────────────────────────────────
@app.get("/health", tags=["System"], summary="Health check")
async def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }
