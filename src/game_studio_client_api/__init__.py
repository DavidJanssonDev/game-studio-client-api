"""
Generic building blocks for typed clients of game studios' web APIs.

A studio package (for example ``riot_api``) is built from four layers. This
package provides layer 1 and the base classes for layers 2 to 4:

    4. Facade      ApiFacade[EndpointsT, ReturnsT]   pairs routing with return values
    3. Endpoints   Endpoint and Returns dataclasses  which call to make, what comes back
    2. Studio core StudioCore[RouteT]                URLs, authentication, errors
    1. HTTP client HttpClient                        a thin wrapper around httpx

``RouteT`` is whatever a studio uses to pick a server, such as a platform or a
region. Dependencies only point downwards, and this package knows nothing about
any particular studio.
"""

from .core.studio_core import StudioCore
from .endpoints.endpoint import DELETE, GET, HEAD, OPTIONS, PATCH, POST, PUT, Endpoint
from .endpoints.paths import PathValue
from .endpoints.returns import RETURNS, Returns, ReturnsSlot
from .endpoints.shapes import FromPayload, Obj, Objs, ResponseShape, Strs
from .exceptions import GameApiError, PayloadError, TransportError
from .facades.api_facade import ApiFacade, EndpointGroup
from .http.client import HttpClient
from .http.method import HttpMethod
from .http.response import HttpResponse
from .json_types import JsonObject, JsonValue, QueryParams
from .payload import get_bool, get_int, get_object, get_objects, get_str

__all__ = [
    "DELETE",
    "GET",
    "HEAD",
    "OPTIONS",
    "PATCH",
    "POST",
    "PUT",
    "RETURNS",
    "ApiFacade",
    "Endpoint",
    "EndpointGroup",
    "FromPayload",
    "GameApiError",
    "HttpClient",
    "HttpMethod",
    "HttpResponse",
    "JsonObject",
    "JsonValue",
    "Obj",
    "Objs",
    "PathValue",
    "PayloadError",
    "QueryParams",
    "ResponseShape",
    "Returns",
    "ReturnsSlot",
    "StudioCore",
    "Strs",
    "TransportError",
    "get_bool",
    "get_int",
    "get_object",
    "get_objects",
    "get_str",
]