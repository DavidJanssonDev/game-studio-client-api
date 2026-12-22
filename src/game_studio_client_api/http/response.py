
# =====================================
#              IMPORTS
# =====================================

from collections.abc import Mapping
from dataclasses import dataclass

from ..json_types import JsonValue

# =====================================
#              CLASSES
# =====================================


@dataclass(frozen=True, slots=True)
class HttpResponse:
    """
    What came back from the server.

    Attributes:
        status_code: The HTTP status code.
        headers: The response headers (lookups ignore capitalisation).
        payload: The body parsed as JSON, the raw text if the body isn't JSON,
            or None if the body is empty.
    """
    status_code: int
    headers: Mapping[str, str]
    payload: JsonValue = None

    @property
    def ok(self) -> bool:
        """True for any 2xx status code."""
        return 200 <= self.status_code < 300
