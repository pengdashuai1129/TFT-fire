from __future__ import annotations

from fastapi import APIRouter

from ...bootstrap.container import Container
from ..schemas import SuggestionsResponse


def create_suggestions_router(container: Container) -> APIRouter:
    router = APIRouter()

    @router.get("/v1/suggestions", response_model=SuggestionsResponse)
    def suggestions() -> SuggestionsResponse:
        return SuggestionsResponse()

    return router
