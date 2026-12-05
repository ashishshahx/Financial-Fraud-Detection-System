"""FastAPI application factory for the fraud detection backend."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.backend.api import router as api_router
from app.backend.config import get_settings
from app.backend.database import init_db
from app.backend.services import get_model_service, get_prediction_service, get_explanation_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting fraud detection API...")
    settings = get_settings()

    # Initialize database
    try:
        init_db()
        logger.info("Database initialized")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")

    # Load model artifacts
    try:
        model_service = get_model_service()
        if model_service.is_loaded:
            logger.info(f"Model loaded: {model_service.metadata.get('model_name', 'unknown')}")
        else:
            logger.warning("Model failed to load")
    except Exception as e:
        logger.error(f"Model loading failed: {e}")

    # Initialize SHAP explainer
    try:
        get_explanation_service()
        logger.info("SHAP explainer initialized")
    except Exception as e:
        logger.warning(f"SHAP initialization failed: {e}")

    yield

    # Shutdown
    logger.info("Shutting down fraud detection API...")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description="AI-Based Financial Fraud Detection API",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, restrict to frontend domain
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API routes
    app.include_router(api_router)

    return app


# For running with uvicorn directly
app = create_app()

if __name__ == "__main__":
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "app.backend.main:app",
        host=settings.backend_host,
        port=settings.backend_port,
        reload=settings.app_env == "development",
    )