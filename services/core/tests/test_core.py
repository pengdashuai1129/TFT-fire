from __future__ import annotations

import asyncio
import json
import os
import re
import sys
from pathlib import Path

import httpx
import pytest
import websockets
from websockets.exceptions import ConnectionClosed

ROOT = Path(__file__).resolve().parents[1]
MAX_FRAME_BYTES = 16


async def _run_core() -> None:
    env = {
        **os.environ,
        "PYTHONPATH": str(ROOT / "src"),
        "PYTHONUNBUFFERED": "1",
        "PYTHONIOENCODING": "utf-8",
    }

    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        "-m",
        "tft_fire",
        "--port",
        "0",
        "--max-frame-bytes",
        str(MAX_FRAME_BYTES),
        cwd=str(ROOT),
        env=env,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )

    try:
        assert proc.stdout is not None
        line = await asyncio.wait_for(proc.stdout.readline(), timeout=15)
        handshake = json.loads(line)
        assert isinstance(handshake["port"], int)
        assert handshake["protocolVersion"] == 1

        base = f"http://127.0.0.1:{handshake['port']}"
        headers = {"X-TFT-Token": handshake["token"]}

        async with httpx.AsyncClient(timeout=5) as client:
            health = await client.get(f"{base}/health")
            assert health.status_code == 200
            assert health.json()["status"] == "ok"

            # Docs are disabled unless explicitly requested.
            assert (await client.get(f"{base}/docs")).status_code == 404

            assert (await client.get(f"{base}/v1/state")).status_code == 401

            state = await client.get(f"{base}/v1/state", headers=headers)
            assert state.status_code == 200
            assert state.json()["source"] == "stub"
            assert "setNumber" in state.json()

            too_large = await client.post(
                f"{base}/v1/frames",
                headers=headers,
                content=b"x" * (MAX_FRAME_BYTES + 1),
            )
            assert too_large.status_code == 413

            frame = await client.post(f"{base}/v1/frames", headers=headers, content=b"frame")
            assert frame.status_code == 200
            assert frame.json()["bytes"] == 5

            kb = await client.get(f"{base}/v1/kb/status", headers=headers)
            assert kb.status_code == 200
            assert kb.json()["loaded"] is False
            assert kb.json()["error"]

            reload = await client.post(f"{base}/v1/kb/reload", headers=headers)
            assert reload.status_code == 200
            assert reload.json()["loaded"] is False

        ws_url = f"ws://127.0.0.1:{handshake['port']}/v1/events"

        async with websockets.connect(ws_url, additional_headers=headers) as ws:
            message = json.loads(await asyncio.wait_for(ws.recv(), timeout=5))
            assert message["type"] == "state.snapshot"
            assert message["v"] == 1
            assert re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$", message["ts"])

        conflict = websockets.connect(ws_url, additional_headers={"X-TFT-Token": "wrong"})
        async with conflict as ws:
            with pytest.raises(ConnectionClosed) as excinfo:
                await asyncio.wait_for(ws.recv(), timeout=5)
            assert excinfo.value.rcvd is not None
            assert excinfo.value.rcvd.code == 4401
    finally:
        proc.kill()
        await proc.wait()


def test_core_end_to_end() -> None:
    asyncio.run(_run_core())
