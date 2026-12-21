import httpx
import pytest
from demo_studio import Player, make_core

from game_studio_client_api import GET, GetEndpoint, Obj, Strs


def respond(request: httpx.Request) -> httpx.Response:
    assert request.headers["X-Demo-Key"] == "secret"
    return httpx.Response(200, json={"name": "Ada", "level": 3})


def test_an_unbound_endpoint_cannot_be_called() -> None:
    endpoint: GetEndpoint[str, Player] = GET(str, Obj(Player), "/players/{player_id}")

    with pytest.raises(RuntimeError, match="bind"):
        endpoint("eu", player_id="7")


def test_a_bound_endpoint_fetches_and_builds_the_model() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == "https://eu.example.test/players/7?page=2"
        return respond(request)

    endpoint: GetEndpoint[str, Player] = GET(str, Obj(Player), "/players/{player_id}")
    bound = endpoint.bind(make_core(handler))

    assert bound("eu", player_id="7", query={"page": 2}) == Player("Ada", 3)


def test_the_base_url_is_put_in_front_of_the_path() -> None:
    endpoint: GetEndpoint[str, list[str]] = GET(str, Strs(), "/ids", "/api/v1")

    assert endpoint.path == "/api/v1/ids"


def test_bind_returns_a_copy_and_leaves_the_original_unbound() -> None:
    endpoint: GetEndpoint[str, Player] = GET(str, Obj(Player), "/players/{player_id}")
    bound = endpoint.bind(make_core(respond))

    assert endpoint.core is None
    assert bound.core is not None


def test_a_wrong_path_argument_is_rejected() -> None:
    endpoint: GetEndpoint[str, Player] = GET(str, Obj(Player), "/players/{player_id}")
    bound = endpoint.bind(make_core(respond))

    with pytest.raises(TypeError, match="playerId"):
        bound("eu", playerId="7")