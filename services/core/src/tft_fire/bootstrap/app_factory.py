from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from ..api.routes import (
    create_frames_router,
    create_health_router,
    create_kb_router,
    create_state_router,
    create_suggestions_router,
)
from ..api.schemas import ErrorPayload
from ..api.ws import create_events_router
from ..config import SERVICE_VERSION, Settings
from .container import Container, build_container


def create_app(settings: Settings) -> FastAPI:
    container: Container = build_container(settings)

    app = FastAPI(
        title="TFT-fire Core",
        version=SERVICE_VERSION,
        docs_url="/docs" if settings.dev_docs else None,
        openapi_url="/openapi.json" if settings.dev_docs else None,
    )
    app.state.container = container

    @app.middleware("http")
    async def token_guard(request: Request, call_next):
        if request.url.path.startswith("/v1") and request.headers.get("x-tft-token") != settings.token:
            return JSONResponse(
                status_code=401,
                content=ErrorPayload(code="TF-5001", message="invalid or missing token").model_dump(),
            )
        return await call_next(request)

    app.include_router(create_health_router(container))
    app.include_router(create_state_router(container))
    app.include_router(create_frames_router(container))
    app.include_router(create_suggestions_router(container))
    app.include_router(create_kb_router(container))
    app.include_router(create_events_router(container))
    return app
