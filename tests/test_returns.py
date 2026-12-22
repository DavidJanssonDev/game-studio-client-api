import json
from collections.abc import Callable

import httpx
import pytest

from examples.demo.models import Player
from examples.demo.studio import DemoCore
from game_studio_client_api import (
    DELETE,
    GET,
    HEAD,
    OPTIONS,
    PATCH,
    POST,
    PUT,
    RETURNS,
    Endpoint,
    HttpClient,
    HttpMethod,
    Obj,
    Returns,
)

type Handler = Callable[[httpx.Request], httpx.Response]


def core_for(handler: Handler) -> DemoCore:
    http = HttpClient(client=httpx.Client(transport=httpx.MockTransport(handler)))
    return DemoCore("demo-key", http)


def player_response(request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, json={"name": "Ada", "level": 3})


def test_an_unbound_call_is_rejected() -> None:
    returns: Returns[str, Player] = RETURNS(str, Obj(Player))

    with pytest.raises(RuntimeError, match="bind"):
        returns("eu", player_id="7")


def test_a_bound_get_fetches_and_builds_the_model() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "GET"
        assert str(request.url) == "https://eu.demo-games.test/players/7?page=2"
        assert request.headers["Authorization"] == "Bearer demo-key"
        return player_response(request)

    returns: Returns[str, Player] = RETURNS(str, Obj(Player))
    bound = returns.bind(GET("/players/{player_id}"), core_for(handler))

    assert bound("eu", player_id="7", query={"page": 2}) == Player("Ada", 3)


def test_a_bound_post_sends_the_body() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert json.loads(request.content) == {"name": "Ada"}
        return httpx.Response(201, json={"name": "Ada", "level": 1})

    returns: Returns[str, Player] = RETURNS(str, Obj(Player))
    bound = returns.bind(POST("/players"), core_for(handler))

    assert bound("eu", body={"name": "Ada"}) == Player("Ada", 1)


def test_bind_returns_a_copy_and_leaves_the_original_unbound() -> None:
    returns: Returns[str, Player] = RETURNS(str, Obj(Player))
    endpoint = GET("/players/{player_id}")
    bound = returns.bind(endpoint, core_for(player_response))

    assert returns.core is None
    assert returns.endpoint is None
    assert bound.core is not None
    assert bound.endpoint == endpoint


def test_a_wrong_path_argument_is_rejected() -> None:
    returns: Returns[str, Player] = RETURNS(str, Obj(Player))
    bound = returns.bind(GET("/players/{player_id}"), core_for(player_response))

    with pytest.raises(TypeError, match="playerId"):
        bound("eu", playerId="7")


def test_each_helper_uses_its_own_method() -> None:
    helpers: list[tuple[Callable[[str], Endpoint], HttpMethod]] = [
        (GET, HttpMethod.GET),
        (POST, HttpMethod.POST),
        (PUT, HttpMethod.PUT),
        (PATCH, HttpMethod.PATCH),
        (DELETE, HttpMethod.DELETE),
        (HEAD, HttpMethod.HEAD),
        (OPTIONS, HttpMethod.OPTIONS),
    ]

    for helper, method in helpers:
        assert helper("/x").method == method


def test_the_base_url_is_put_in_front_of_the_path() -> None:
    assert GET("/ids", "/api/v1").path == "/api/v1/ids"