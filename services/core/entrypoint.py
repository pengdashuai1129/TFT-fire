"""Entry point used by PyInstaller when packaging the sidecar."""

from tft_fire.__main__ import main

if __name__ == "__main__":
    raise SystemExit(main())
