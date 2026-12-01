from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request, status

from ...bootstrap.container import Container
from ..schemas import FrameAckResponse


def create_frames_router(container: Container) -> APIRouter:
    router = APIRouter()

    @router.post("/v1/frames", response_model=FrameAckResponse)
    async def frames(request: Request) -> FrameAckResponse:
        limit = container.settings.max_frame_bytes

        content_length = request.headers.get("content-length")
        if content_length is not None:
            try:
                declared = int(content_length)
            except ValueError as exc:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="invalid content-length") from exc
            if declared > limit:
                raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="frame too large")

        chunks: list[bytes] = []
        total = 0
        async for chunk in request.stream():
            total += len(chunk)
            if total > limit:
                raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="frame too large")
            chunks.append(chunk)

        ack = container.frame_service.submit(b"".join(chunks), request.headers.get("x-frame-ts"))
        return FrameAckResponse(accepted=ack.accepted, bytes=ack.bytes, ts=ack.ts)

    return router
