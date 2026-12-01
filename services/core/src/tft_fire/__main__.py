from __future__ import annotations

import argparse
import json
import os
import secrets
import socket
import sys

import uvicorn

from .bootstrap.app_factory import create_app
from .config import DEFAULT_MAX_FRAME_BYTES, PROTOCOL_VERSION, Settings


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="tft-fire-core")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--token", default=None)
    parser.add_argument("--max-frame-bytes", type=int, default=DEFAULT_MAX_FRAME_BYTES)
    parser.add_argument("--kb-dir", default=os.environ.get("TFT_KB_DIR"), help="active KB directory")
    parser.add_argument(
        "--dev-docs",
        action="store_true",
        default=os.environ.get("TFT_DEV_DOCS") == "1",
        help="Expose /docs and /openapi.json. Disabled by default.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    settings = Settings(
        token=args.token or secrets.token_urlsafe(24),
        host=args.host,
        port=args.port,
        dev_docs=args.dev_docs,
        max_frame_bytes=args.max_frame_bytes,
        kb_dir=args.kb_dir,
    )
    app = create_app(settings)

    # Bind first so we can report the actual port before uvicorn starts serving.
    # Do not set SO_REUSEADDR: on Windows it allows two listeners on the same port.
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind((settings.host, settings.port))
    sock.setblocking(False)
    port = sock.getsockname()[1]

    handshake = {
        "port": port,
        "token": settings.token,
        "protocolVersion": PROTOCOL_VERSION,
        "pid": os.getpid(),
    }
    print(json.dumps(handshake), flush=True)

    config = uvicorn.Config(
        app,
        host=settings.host,
        port=port,
        log_level="warning",
        access_log=False,
    )
    server = uvicorn.Server(config)
    try:
        server.run(sockets=[sock])
    except KeyboardInterrupt:
        pass
    finally:
        sock.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
