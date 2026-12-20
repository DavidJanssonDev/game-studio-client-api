from ..json_types import JsonValue


class GameApiError(Exception):
    """Base for every error raised by this library."""

    def __init__(
        self, message: str, *, status_code: int | None = None, payload: JsonValue = None
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.payload = payload


class TransportError(GameApiError):
    """The request never produced a response (timeout, DNS, connection...)."""


class PayloadError(GameApiError):
    """The response was successful but not shaped the way the model expects."""
