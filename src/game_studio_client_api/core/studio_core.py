# =====================================
#              IMPORTS
# =====================================

from abc import ABC, abstractmethod
from collections.abc import Mapping

from ..http.client import HttpClient
from ..http.method import HttpMethod
from ..http.response import HttpResponse
from ..json_types import JsonValue, QueryParams

# =====================================
#      GENERIC BASE CLASS
# =====================================


class StudioCore[RouteT](ABC):
    """
    Layer 2: what all of one studio's APIs have in common.

    A studio package subclasses this once and fills in three things:

    * ``build_url``: how a route and a path become a full URL
    * ``auth_headers``: how every request is authenticated
    * ``raise_for_error``: how error responses become exceptions

    ``RouteT`` is the type the studio uses to pick a server, for example an
    enum of platforms and regions.
    """

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    @abstractmethod
    def build_url(self, route: RouteT, path: str) -> str:
        """Turn a route and a path such as ``/players/7`` into a full URL."""

    @abstractmethod
    def auth_headers(self) -> Mapping[str, str]:
        """Return the headers that authenticate every request (an API key, a token...)."""

    @abstractmethod
    def raise_for_error(self, response: HttpResponse) -> None:
        """Raise a studio-specific exception if the response is an error.

        Do nothing for successful responses.
        """

    def request(
        self,
        method: HttpMethod,
        route: RouteT,
        path: str,
        *,
        params: QueryParams | None = None,
        json: JsonValue = None,
    ) -> JsonValue:
        """
        Send an authenticated request and return the parsed response body.

        Raises:
            TransportError: If there was no response.
            GameApiError: Whatever ``raise_for_error`` raises for an error response.
        """
        response = self._http.request(
            method,
            self.build_url(route, path),
            headers=self.auth_headers(),
            params=params,
            json=json,
        )
        self.raise_for_error(response)
        return response.payload

    def get(
        self,
        route: RouteT,
        path: str,
        params: QueryParams | None = None,
    ) -> JsonValue:
        """Shortcut for a GET request. See ``request``."""
        return self.request(HttpMethod.GET, route, path, params=params)
