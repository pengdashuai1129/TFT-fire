from __future__ import annotations

from dataclasses import dataclass

PROTOCOL_VERSION = 1
SERVICE_VERSION = "0.1.0"
DEFAULT_MAX_FRAME_BYTES = 8 * 1024 * 1024


@dataclass(frozen=True, slots=True)
class Settings:
    """Runtime settings for the core service."""

    token: str
    host: str = "127.0.0.1"
    port: int = 0
    dev_docs: bool = False
    dev: bool = True
    max_frame_bytes: int = DEFAULT_MAX_FRAME_BYTES
    kb_dir: str | None = None
