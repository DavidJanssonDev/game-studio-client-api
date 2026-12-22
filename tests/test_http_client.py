import json
from collections.abc import Callable

import httpx
import pytest

from game_studio_client_api import HttpClient, HttpMethod, TransportError

type Handler = Callable[[httpx.Request], httpx.Response]

URL = "https://example.test/items"


def make_http(handler: Handler) -> HttpClient:
    return HttpClient(client=httpx.Client(transport=httpx.MockTransport(handler)))


def test_json_body_becomes_the_payload() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"name": "Ada"})

    response = make_http(handler).get(URL)

    assert response.ok
    assert response.status_code == 200
    assert response.payload == {"name": "Ada"}


def test_non_json_body_becomes_text() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="hello")

    assert make_http(handler).get(URL).payload == "hello"


def test_empty_body_becomes_none() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(204)

    assert make_http(handler).get(URL).payload is None


def test_error_status_does_not_raise() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, json={"error": "boom"})

    response = make_http(handler).get(URL)

    assert not response.ok
    assert response.status_code == 500


def test_headers_params_and_json_are_sent() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.headers["X-Test"] == "1"
        assert request.url.params["page"] == "2"
        assert json.loads(request.content) == {"name": "Ada"}
        return httpx.Response(201)

    response = make_http(handler).post(
        URL, headers={"X-Test": "1"}, params={"page": 2}, json={"name": "Ada"}
    )

    assert response.status_code == 201


def test_every_helper_sends_its_own_method() -> None:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.method)
        return httpx.Response(200)

    http = make_http(handler)
    http.get(URL)
    http.post(URL)
    http.put(URL)
    http.patch(URL)
    http.delete(URL)
    http.head(URL)
    http.options(URL)

    assert seen == [method.value for method in HttpMethod]


def test_network_failure_becomes_transport_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused")

    with pytest.raises(TransportError, match="connection refused"):
        make_http(handler).get(URL)


def test_request_hook_runs_before_each_request() -> None:
    calls: list[tuple[HttpMethod, str]] = []

    def hook(method: HttpMethod, url: str) -> None:
        calls.append((method, url))

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200)

    http = HttpClient(
        client=httpx.Client(transport=httpx.MockTransport(handler)),
        on_request=hook,
    )
    http.get(URL)

    assert calls == [(HttpMethod.GET, URL)]