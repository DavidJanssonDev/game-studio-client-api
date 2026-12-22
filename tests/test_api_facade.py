from dataclasses import dataclass

import pytest

from examples.demo import endpoints, responses
from examples.demo.fake_server import make_http
from examples.demo.models import Player
from examples.demo.studio import DemoCore
from game_studio_client_api import GET, RETURNS, ApiFacade, Endpoint, Obj, Returns


class DemoApi(ApiFacade[endpoints.DemoEndpoints, responses.DemoEndpoints]):
    """The demo's whole API definition."""


class ChildApi(DemoApi):
    """A subclass of a facade keeps its parent's dataclasses."""


@dataclass(frozen=True, slots=True)
class OneEndpoints:
    GetById: Endpoint = GET("/one/{id}")
    GetAll: Endpoint = GET("/one")


@dataclass(frozen=True, slots=True)
class OneReturns:
    GetById: Returns[str, Player] = RETURNS(str, Obj(Player))
    GetExtra: Returns[str, Player] = RETURNS(str, Obj(Player))


class MismatchedApi(ApiFacade[OneEndpoints, OneReturns]):
    pass


@dataclass(frozen=True, slots=True)
class NoDefaultEndpoints:
    GetById: Endpoint  # no default value


class NoDefaultApi(ApiFacade[NoDefaultEndpoints, OneReturns]):
    pass


def make_core() -> DemoCore:
    return DemoCore("demo-key", make_http())


def test_every_endpoint_in_the_tree_is_bound() -> None:
    api = DemoApi(make_core()).endpoints

    assert api.Players.GetById("eu", player_id="7") == Player("Ada", 3)
    assert [p.name for p in api.Players.GetAll("eu")] == ["Ada", "Bo"]
    assert api.Players.Create("eu", body={"name": "Cy"}) == Player("Cy", 1)
    assert api.Items.GetNames("eu") == ["sword", "shield", "potion"]


def test_the_definitions_themselves_stay_unbound() -> None:
    DemoApi(make_core())

    assert responses.DemoEndpoints().Players.GetById.core is None


def test_a_subclass_of_a_facade_keeps_the_endpoints() -> None:
    api = ChildApi(make_core()).endpoints

    assert api.Items.GetNames("eu") == ["sword", "shield", "potion"]


def test_every_mismatch_is_reported_at_once() -> None:
    with pytest.raises(TypeError) as exc_info:
        MismatchedApi(make_core())

    message = str(exc_info.value)
    assert "class names differ" in message
    assert "OneEndpoints.GetAll" in message
    assert "OneEndpoints.GetExtra" in message


def test_a_variable_without_a_default_is_rejected() -> None:
    with pytest.raises(TypeError, match="default"):
        NoDefaultApi(make_core())


def test_a_facade_that_is_not_subclassed_is_rejected() -> None:
    with pytest.raises(TypeError, match="subclass"):
        ApiFacade[endpoints.DemoEndpoints, responses.DemoEndpoints](make_core())