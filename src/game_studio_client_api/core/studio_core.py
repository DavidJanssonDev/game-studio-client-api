from abc import ABC, abstractmethod
from collections.abc import Mapping

from ..http.client import HttpClient
from ..http.method import HttpMethod
from ..http.response import HttpResponse
from ..json_types import JsonValue, QueryParams


class StudioCore[RouteT](ABC):
    """
    Layer 2: everything one studio's APIs have in common.

    RouteT is the studio's routing type (for Riot: a platform or a region).
    """

    def __init__(self, http: HttpClient) -> None:
        self._http = http

    @abstractmethod
    def build_url(self, route: RouteT, path: str) -> str:
        """Turn a route and path into a full URL."""

    @abstractmethod
    def auth_headers(self) -> Mapping[str, str]:
        """Headers that authenticate every request."""

    @abstractmethod
    def raise_for_error(self, response: HttpResponse) -> None:
        """Raise a studio-specific exception if the response is an error."""

    def request(
        self,
        method: HttpMethod,
        route: RouteT,
        path: str,
        *,
        params: QueryParams | None = None,
        json: JsonValue = None,
    ) -> JsonValue:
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
        return self.request(HttpMethod.GET, route, path, params=params)
