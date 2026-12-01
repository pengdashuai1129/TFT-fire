from __future__ import annotations

from fastapi import APIRouter

from ...bootstrap.container import Container
from ..schemas import StateSnapshot


def create_state_router(container: Container) -> APIRouter:
    router = APIRouter()

    @router.get("/v1/state", response_model=StateSnapshot)
    def state() -> StateSnapshot:
        return StateSnapshot.from_domain(container.state_service.snapshot())

    return router
