from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class Observed(Generic[T]):
    """A field value plus where it came from and how long it stays valid.

    The fusion rules (primary/backup source, TTL, conflict policy) live in
    docs/架构.md §2.1; this type is the runtime shape they produce.
    """

    value: T
    source: str
    confidence: float
    observed_at: float
    ttl_seconds: float

    def is_fresh(self, now: float) -> bool:
        return now - self.observed_at <= self.ttl_seconds
