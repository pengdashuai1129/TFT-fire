from __future__ import annotations

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    protocolVersion: int
    pid: int
    uptimeSeconds: float
