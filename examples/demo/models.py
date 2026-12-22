from dataclasses import dataclass
from typing import Self

from game_studio_client_api import JsonObject, get_int, get_str


@dataclass(frozen=True, slots=True)
class Player:
    name: str
    level: int

    @classmethod
    def from_payload(cls, data: JsonObject) -> Self:
        return cls(name=get_str(data, "name"), level=get_int(data, "level"))