from fastapi import FastAPI
from app.core.config import settings


def init_app(app: FastAPI) -> None:
    """Initialize the FastAPI application with routers and middleware."""
    from backend.api.v1.routers.assistant_router import router as assistant_router

    # Include routers
    app.include_router(
        assistant_router,
        prefix=settings.API_V1_PREFIX,
    )

    # Store settings in app state
    app.state.settings = settings
