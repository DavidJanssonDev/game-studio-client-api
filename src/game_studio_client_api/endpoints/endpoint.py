"""The routing half of an endpoint: which HTTP method and which path."""

# =====================================
#              IMPORTS
# =====================================

from dataclasses import dataclass

from ..http.method import HttpMethod

# =====================================
#              CLASSES
# =====================================


@dataclass(frozen=True, slots=True)
class Endpoint:
    """
    An HTTP method and a path template such as ``/players/{player_id}``.

    Create one with ``GET(...)``, ``POST(...)`` or one of the other helpers.
    It says nothing about what comes back. That is described by a ``Returns``
    with the same name in a second dataclass.
    """

    method: HttpMethod
    path: str

# =====================================
#           HTTP METHODS
# =====================================

def GET(path: str, base_url: str = "") -> Endpoint:
    """A GET endpoint. ``base_url`` is put in front of ``path``."""
    return Endpoint(HttpMethod.GET, f"{base_url}{path}")


def POST(path: str, base_url: str = "") -> Endpoint:
    """A POST endpoint. Send a body with ``body=...`` when calling it."""
    return Endpoint(HttpMethod.POST, f"{base_url}{path}")


def PUT(path: str, base_url: str = "") -> Endpoint:
    """A PUT endpoint."""
    return Endpoint(HttpMethod.PUT, f"{base_url}{path}")


def PATCH(path: str, base_url: str = "") -> Endpoint:
    """A PATCH endpoint."""
    return Endpoint(HttpMethod.PATCH, f"{base_url}{path}")


def DELETE(path: str, base_url: str = "") -> Endpoint:
    """A DELETE endpoint."""
    return Endpoint(HttpMethod.DELETE, f"{base_url}{path}")


def HEAD(path: str, base_url: str = "") -> Endpoint:
    """A HEAD endpoint."""
    return Endpoint(HttpMethod.HEAD, f"{base_url}{path}")


def OPTIONS(path: str, base_url: str = "") -> Endpoint:
    """An OPTIONS endpoint."""
    return Endpoint(HttpMethod.OPTIONS, f"{base_url}{path}")