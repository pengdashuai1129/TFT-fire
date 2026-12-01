from __future__ import annotations

import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from ...bootstrap.container import Container
from ..schemas import HeartbeatPayload, StateSnapshot, envelope

HEARTBEAT_SECONDS = 15


def create_events_router(container: Container) -> APIRouter:
    router = APIRouter()

    @router.websocket("/v1/events")
    async def events(ws: WebSocket) -> None:
        # Authentication travels in the header, never in the query string.
        if ws.headers.get("x-tft-token") != container.settings.token:
            # Accept first so a WS close frame (4401) can actually reach the client.
            await ws.accept()
            await ws.close(code=4401, reason="invalid token")
            return

        await ws.accept()
        seq = 0

        def next_seq() -> int:
            nonlocal seq
            seq += 1
            return seq

        try:
            snapshot = StateSnapshot.from_domain(container.state_service.snapshot()).model_dump(by_alias=True)
            await ws.send_json(envelope(next_seq(), "state.snapshot", snapshot))

            while True:
                try:
                    await asyncio.wait_for(ws.receive_text(), timeout=HEARTBEAT_SECONDS)
                except TimeoutError:
                    payload = HeartbeatPayload(uptimeSeconds=container.uptime_seconds()).model_dump()
                    await ws.send_json(envelope(next_seq(), "heartbeat", payload))
        except WebSocketDisconnect:
            return

    return router
