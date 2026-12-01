"""Abstract ports implemented by infrastructure adapters."""

from .data_source import DataSource
from .frame_sink import FrameSink
from .state_provider import StateProvider

__all__ = ["DataSource", "FrameSink", "StateProvider"]
