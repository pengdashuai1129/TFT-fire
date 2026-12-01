from __future__ import annotations

import time
import urllib.error
import urllib.request

USER_AGENT = "TFT-fire/0.1 (+https://github.com/pengdashuai1129/TFT-fire)"


def fetch_text(url: str, attempts: int = 3, timeout: int = 30) -> str:
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            request = urllib.request.Request(
                url,
                headers={
                    "User-Agent": USER_AGENT,
                    "Accept": "text/html,application/json",
                },
            )
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read().decode("utf-8")
        except (urllib.error.URLError, TimeoutError) as exc:
            last_error = exc
            if attempt + 1 < attempts:
                time.sleep(1 + attempt)
    raise RuntimeError(f"fetch failed: {url}: {last_error}")
