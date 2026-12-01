"""Compatibility shim. The application factory lives in bootstrap/."""

from .bootstrap.app_factory import create_app

__all__ = ["create_app"]
