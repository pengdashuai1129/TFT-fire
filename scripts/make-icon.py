"""Generate the app/tray icon without third-party imaging dependencies."""

from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path

SIZE = 256
BLUE = (0x5B, 0x9D, 0xFF, 255)
WHITE = (255, 255, 255, 255)
CLEAR = (0, 0, 0, 0)

LEFT, TOP, RIGHT, BOTTOM, RADIUS = 16, 16, 239, 239, 52


def inside_rounded(x: int, y: int) -> bool:
    if not (LEFT <= x <= RIGHT and TOP <= y <= BOTTOM):
        return False
    cx = min(max(x, LEFT + RADIUS), RIGHT - RADIUS)
    cy = min(max(y, TOP + RADIUS), BOTTOM - RADIUS)
    return (x - cx) ** 2 + (y - cy) ** 2 <= RADIUS * RADIUS


def color_at(x: int, y: int) -> tuple[int, int, int, int]:
    if not inside_rounded(x, y):
        return CLEAR
    is_horizontal_bar = 72 <= x <= 183 and 84 <= y <= 116
    is_vertical_bar = 112 <= x <= 143 and 84 <= y <= 196
    return WHITE if (is_horizontal_bar or is_vertical_bar) else BLUE


def chunk(tag: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


def build_png() -> bytes:
    raw = bytearray()
    for y in range(SIZE):
        raw.append(0)  # filter type: none
        for x in range(SIZE):
            raw.extend(color_at(x, y))

    header = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def main() -> int:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("apps/desktop/resources/icon.png")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(build_png())
    print(f"wrote {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
