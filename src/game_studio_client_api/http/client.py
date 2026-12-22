
# =====================================
#              IMPORTS
# =====================================


from collections.abc import Callable, Mapping
from types import TracebackType
from typing import Self, TypedDict, Unpack

import httpx

from ..exceptions import TransportError
from ..http.method import HttpMethod
from ..http.response import HttpResponse
from ..json_types import JsonValue, QueryParams

# =====================================
#              TYPES
# =====================================

type RequestHook = Callable[[HttpMethod, str], None]

# =====================================
#              CLASSES
# =====================================


class RequestOptions(TypedDict, total=False):
    """The optional keyword arguments shared by ``get``, ``post`` and the other helpers."""

    headers: Mapping[str, str] | None
    params: QueryParams | None
    json: JsonValue


class HttpClient:
    """Layer 1: a thin wrapper around httpx.

    It sends requests and returns ``HttpResponse`` objects. It never raises
    for error status codes (that is the studio core's job), only for network
    failures.

    Args:
        timeout: Seconds to wait for a response.
        client: A ready-made ``httpx.Client``. Tests pass one with a mock transport.
        on_request: A function called before every request, useful for logging
            or showing progress.
    """

    def __init__(
        self,
        *,
        timeout: float = 10.0,
        client: httpx.Client | None = None,
        on_request: RequestHook | None = None,
    ) -> None:
        self._client = client or httpx.Client(timeout=timeout)
        self._on_request = on_request

    def request(
        self,
        method: HttpMethod,
        url: str,
        *,
        headers: Mapping[str, str] | None = None,
        params: QueryParams | None = None,
        json: JsonValue = None,
    ) -> HttpResponse:
        """
        Send one request and return the response.

        Raises:
            TransportError: If no response was received (timeout, connection error...).
        """
        if self._on_request is not None:
            self._on_request(method, url)

        try:
            response = self._client.request(
                method.value, url, headers=headers, params=params, json=json
            )
        except httpx.HTTPError as exc:
            raise TransportError(f"{method.value} {url} failed: {exc}") from exc

        return HttpResponse(
            status_code=response.status_code,
            headers=response.headers,
            payload=self._parse_payload(response),
        )

    @staticmethod
    def _parse_payload(response: httpx.Response) -> JsonValue:
        """JSON if the body is JSON, the raw text if not, None if it is empty."""
        if not response.content:
            return None
        try:
            payload: JsonValue = response.json()
        except ValueError:
            return response.text
        return payload

    # =============================================================================
    #                              HTTP METHODS
    #  # One short helper per HTTP method, so callers can write ``http.get(url)``.
    # =============================================================================


    def get(self, url: str, **options: Unpack[RequestOptions]) -> HttpResponse:
        return self.request(HttpMethod.GET, url, **options)

    def post(self, url: str, **options: Unpack[RequestOptions]) -> HttpResponse:
        return self.request(HttpMethod.POST, url, **options)

    def put(self, url: str, **options: Unpack[RequestOptions]) -> HttpResponse:
        return self.request(HttpMethod.PUT, url, **options)

    def patch(self, url: str, **options: Unpack[RequestOptions]) -> HttpResponse:
        return self.request(HttpMethod.PATCH, url, **options)

    def delete(self, url: str, **options: Unpack[RequestOptions]) -> HttpResponse:
        return self.request(HttpMethod.DELETE, url, **options)

    def head(self, url: str, **options: Unpack[RequestOptions]) -> HttpResponse:
        return self.request(HttpMethod.HEAD, url, **options)

    def options(self, url: str, **options: Unpack[RequestOptions]) -> HttpResponse:
        return self.request(HttpMethod.OPTIONS, url, **options)

    def close(self) -> None:
        """Close the underlying connection pool."""
        self._client.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()
