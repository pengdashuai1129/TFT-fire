from __future__ import annotations

from fastapi import APIRouter

from ...application.kb_service import KbStatus
from ...bootstrap.container import Container
from ..schemas import KbStatusResponse


def _to_response(status: KbStatus) -> KbStatusResponse:
    return KbStatusResponse(
        loaded=status.loaded,
        kbVersion=status.kb_version,
        setNumber=status.set_number,
        gamePatch=status.game_patch,
        dataUpdatedAt=status.data_updated_at,
        counts=status.counts,
        error=status.error,
    )


def create_kb_router(container: Container) -> APIRouter:
    router = APIRouter()

    @router.get("/v1/kb/status", response_model=KbStatusResponse)
    def status() -> KbStatusResponse:
        return _to_response(container.kb_service.status())

    @router.post("/v1/kb/reload", response_model=KbStatusResponse)
    def reload() -> KbStatusResponse:
        container.kb_service.reload()
        return _to_response(container.kb_service.status())

    return router
