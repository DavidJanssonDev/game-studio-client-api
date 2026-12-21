"""Generic building blocks for typed clients of game studios' web APIs.

A studio package (for example ``riot_api``) is built from four layers. This
package provides layer 1 and the base classes for layers 2 to 4:

    4. API facade    ApiFacade[RouteT, EndpointsT]  attaches every endpoint in a dataclass to a core
    3. Endpoints     GET(...) inside dataclasses    which call to make and what comes back
    2. Studio core   StudioCore[RouteT]             URLs, authentication, error mapping
    1. HTTP client   HttpClient                     a thin wrapper around httpx

``RouteT`` is whatever a studio uses to pick a server, such as a platform or a
region. Dependencies only point downwards, and this package knows nothing about
any particular studio.
"""

from .core.studio_core import StudioCore
from .endpoints.get import GET, GetEndpoint
from .endpoints.paths import PathValue
from .endpoints.shapes import FromPayload, Obj, Objs, ResponseShape, Strs
from .endpoints.spec import EndpointSpec
from .exceptions import GameApiError, PayloadError, TransportError
from .facades.api_facade import ApiFacade, EndpointGroup
from .http.client import HttpClient
from .http.method import HttpMethod
from .http.response import HttpResponse
from .json_types import JsonObject, JsonValue, QueryParams
from .payload import get_bool, get_int, get_object, get_objects, get_str

__all__ = [
    "GET",
    "ApiFacade",
    "EndpointGroup",
    "EndpointSpec",
    "FromPayload",
    "GameApiError",
    "GetEndpoint",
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
    "StudioCore",
    "Strs",
    "TransportError",
    "get_bool",
    "get_int",
    "get_object",
    "get_objects",
    "get_str",
]