from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Self

import httpx

from game_studio_client_api import (
    GameApiError,
    HttpClient,
    HttpResponse,
    JsonObject,
    StudioCore,
    get_int,
    get_str,
)

type Handler = Callable[[httpx.Request], httpx.Response]

class DemoCore(StudioCore[str]):
    """A tiny fake studio: the route is a subdomain, the key goes in a header."""

    def build_url(self, route: str, path: str) -> str:
        return f"https://{route}.example.test{path}"

    def auth_headers(self) -> Mapping[str, str]:
        return {"X-Demo-Key": "secret"}

    def raise_for_error(self, response: HttpResponse) -> None:
        if not response.ok:
            raise GameApiError(f"HTTP {response.status_code}", status_code=response.status_code)


@dataclass(frozen=True, slots=True)
class Player:
    name: str
    level: int

    @classmethod
    def from_payload(cls, data: JsonObject) -> Self:
        return cls(name=get_str(data, "name"), level=get_int(data, "level"))

def make_core(handler: Handler) -> DemoCore:
    http = HttpClient(client=httpx.Client(transport=httpx.MockTransport(handler)))
    return DemoCore(http)