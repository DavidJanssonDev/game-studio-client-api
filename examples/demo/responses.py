"""
Generic 2: the return values. The same class names and variables as endpoints.py,
but each variable says what a call returns instead of where to send it.
"""

from dataclasses import dataclass

from game_studio_client_api import RETURNS, Obj, Objs, Returns, Strs

from .models import Player


@dataclass(frozen=True, slots=True)
class PlayerEndpoints:
    GetById: Returns[str, Player] = RETURNS(str, Obj(Player))
    GetAll: Returns[str, list[Player]] = RETURNS(str, Objs(Player))
    Create: Returns[str, Player] = RETURNS(str, Obj(Player))


@dataclass(frozen=True, slots=True)
class ItemEndpoints:
    GetNames: Returns[str, list[str]] = RETURNS(str, Strs())


@dataclass(frozen=True, slots=True)
class DemoEndpoints:
    """The same names as endpoints.py. This is the object you call."""

    Players: PlayerEndpoints = PlayerEndpoints()
    Items: ItemEndpoints = ItemEndpoints()