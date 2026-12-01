from __future__ import annotations

from typing import Any, Protocol


class DataSource(Protocol):
    """Read-only in-match data source.

    Adapters: LCU (lifecycle), Live Client Data API on 2999 (numeric
    hints), screen recognition (primary), Overwolf GEP (future/optional).
    The arbiter owns priority, TTL and conflict rules; adapters only report.
    """

    name: str
    priority: int

    def probe(self) -> bool:
        """Return True if the source looks usable right now (cheap check)."""
        ...

    def read(self, fields: frozenset[str]) -> dict[str, Any]:
        """Return the requested fields that this source can provide."""
        ...

    def healthy(self) -> bool:
        """Return False after repeated failures; the arbiter may skip it."""
        ...

    def cooldown(self) -> float:
        """Seconds to wait before probing this source again."""
        ...
