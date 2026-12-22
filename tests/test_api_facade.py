from dataclasses import dataclass
from typing import ClassVar

import httpx
import pytest
from demo_studio import Player, make_core

from game_studio_client_api import GET, ApiFacade, GetEndpoint, Obj, Objs, Strs


@dataclass(frozen=True, slots=True)
class PlayerEndpoints:
    BASE_URL: ClassVar[str] = "/players"

    GetById: GetEndpoint[str, Player] = GET(str, Obj(Player), "/{player_id}", BASE_URL)
    GetAll: GetEndpoint[str, list[Player]] = GET(str, Objs(Player), "", BASE_URL)


@dataclass(frozen=True, slots=True)
class ItemEndpoints:
    BASE_URL: ClassVar[str] = "/items"

    GetIds: GetEndpoint[str, list[str]] = GET(str, Strs(), "/ids", BASE_URL)


@dataclass(frozen=True, slots=True)
class DemoEndpoints:
    Players: PlayerEndpoints = PlayerEndpoints()
    Items: ItemEndpoints = ItemEndpoints()
    label: str = "demo"  # not an endpoint, so the facade leaves it alone


class DemoApi(ApiFacade[str, DemoEndpoints]):
    """The whole API definition is the dataclasses above plus this line."""


class ChildApi(DemoApi):
    """A subclass of a facade keeps its parent's endpoints."""


@dataclass(frozen=True, slots=True)
class NoDefaults:
    Players: PlayerEndpoints  # no default value


class NoDefaultsApi(ApiFacade[str, NoDefaults]):
    pass


def respond(request: httpx.Request) -> httpx.Response:
    if request.url.path == "/players/7":
        return httpx.Response(200, json={"name": "Ada", "level": 3})
    if request.url.path == "/players":
        return httpx.Response(200, json=[{"name": "Ada", "level": 3}])
    if request.url.path == "/items/ids":
        return httpx.Response(200, json=["sword", "shield"])
    return httpx.Response(404)


def test_every_endpoint_in_the_tree_is_bound() -> None:
    api = DemoApi(make_core(respond))

    assert api.endpoints.Players.GetById("eu", player_id="7") == Player("Ada", 3)
    assert api.endpoints.Players.GetAll("eu") == [Player("Ada", 3)]
    assert api.endpoints.Items.GetIds("eu") == ["sword", "shield"]


def test_variables_that_are_not_endpoints_are_left_alone() -> None:
    api = DemoApi(make_core(respond))

    assert api.endpoints.label == "demo"


def test_the_definitions_themselves_stay_unbound() -> None:
    DemoApi(make_core(respond))

    assert DemoEndpoints().Players.GetById.core is None


def test_a_subclass_of_a_facade_keeps_the_endpoints() -> None:
    api = ChildApi(make_core(respond))

    assert api.endpoints.Items.GetIds("eu") == ["sword", "shield"]


def test_a_variable_without_a_default_is_rejected() -> None:
    with pytest.raises(TypeError, match="default"):
        NoDefaultsApi(make_core(respond))


def test_a_facade_that_is_not_subclassed_is_rejected() -> None:
    with pytest.raises(TypeError, match="subclass"):
        ApiFacade[str, DemoEndpoints](make_core(respond))