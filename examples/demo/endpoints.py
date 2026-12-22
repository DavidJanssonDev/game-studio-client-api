"""Generic 1: the routing. Every endpoint's HTTP method and path, and nothing else."""

from dataclasses import dataclass
from typing import ClassVar

from game_studio_client_api import GET, POST, Endpoint


@dataclass(frozen=True, slots=True)
class PlayerEndpoints:
    BASE_URL: ClassVar[str] = "/players"

    GetById: Endpoint = GET("/{player_id}", BASE_URL)
    GetAll: Endpoint = GET("", BASE_URL)
    Create: Endpoint = POST("", BASE_URL)


@dataclass(frozen=True, slots=True)
class ItemEndpoints:
    BASE_URL: ClassVar[str] = "/items"

    GetNames: Endpoint = GET("/names", BASE_URL)


@dataclass(frozen=True, slots=True)
class DemoEndpoints:
    """Every endpoint of the demo API. To add one, add a variable here."""

    Players: PlayerEndpoints = PlayerEndpoints()
    Items: ItemEndpoints = ItemEndpoints()