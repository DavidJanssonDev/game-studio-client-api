"""
Exceptions raised by the library.

Every error inherits from ``GameApiError``, so ``except GameApiError`` catches
all of them. Studio packages add their own subclasses (for example a
``NotFoundError`` for HTTP 404).
"""
# =====================================
#              IMPORTS
# =====================================
from .json_types import JsonValue

# =====================================
#              Exception
# =====================================


class GameApiError(Exception):
    """
    Base class for every error raised by the library.

    Attributes:
        message: A human-readable description.
        status_code: The HTTP status code, or None if there was no response.
        payload: The response body (or the JSON that caused the error), if any.
    """

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        payload: JsonValue = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.payload = payload


class TransportError(GameApiError):
    """The request never produced a response (timeout, DNS failure, refused connection)."""


class PayloadError(GameApiError):
    """The response was successful, but its JSON doesn't have the expected shape."""
