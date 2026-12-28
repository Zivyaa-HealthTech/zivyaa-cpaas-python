"""Zivyaa CPaaS for Python: email and WhatsApp from your own server."""
from ._core import VERSION as __version__, Zivyaa, ZivyaaError, webhook_event

__all__ = ["Zivyaa", "ZivyaaError", "webhook_event", "__version__"]
