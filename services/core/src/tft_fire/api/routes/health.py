from __future__ import annotations

import os

from fastapi import APIRouter

from ...bootstrap.container import Container
from ...config import PROTOCOL_VERSION, SERVICE_VERSION
from ..schemas import HealthResponse


def create_health_router(container: Container) -> APIRouter:
    router = APIRouter()

    @router.get("/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse(
            status="ok",
            service="tft-fire-core",
            version=SERVICE_VERSION,
            protocolVersion=PROTOCOL_VERSION,
            pid=os.getpid(),
            uptimeSeconds=container.uptime_seconds(),
        )

    return router
