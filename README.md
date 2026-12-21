# game-studio-client-api

Generic building blocks for writing typed Python clients for game studios' web APIs. It is the shared core behind [riot-api-python-wrapper](https://github.com/DavidJanssonDev/riot-api-python-wrapper), and it knows nothing about any particular studio.

> **Status:** early development. Not published on PyPI yet.

## What it gives you

- An HTTP client on httpx with every HTTP method and a request hook
- Endpoints written as data: `GET(Region, Obj(Account), "/accounts/{puuid}", BASE_URL)` inside a dataclass
- Typed results: an endpoint's type says what a call returns and which kind of route it accepts
- A facade that attaches every endpoint in a dataclass to a studio core
- Typed JSON (`JsonValue`) and helpers that check a field's type, so a changed API response fails with a clear message
- One exception hierarchy (`GameApiError`, `TransportError`, `PayloadError`)
- No `Any` anywhere. Pyright runs in strict mode.

## The four layers

```txt
4. API facade    ApiFacade[RouteT, EndpointsT]   attaches every endpoint in a dataclass to a core
3. Endpoints     GET(...) inside dataclasses     which call to make and what comes back
2. Studio core   StudioCore[RouteT]              URLs, authentication, error mapping
1. HTTP client   HttpClient                      a thin wrapper around httpx
```

`RouteT` is whatever your studio uses to pick a server, such as an enum of regions. Dependencies only point downwards.

| Layer | You write | This library provides |
| --- | --- | --- |
| 1 | nothing | `HttpClient`, `HttpMethod`, `HttpResponse` |
| 2 | one subclass of `StudioCore` | request flow, `get`, `request` |
| 3 | dataclasses of `GET(...)` endpoints, plus one model per response | `GET`, `GetEndpoint`, `Obj`, `Objs`, `Strs` |
| 4 | a one-line subclass of `ApiFacade` | binding every endpoint to the core |

## Install

Not on PyPI yet, so install from a git tag:

```bash
uv add git+https://github.com/DavidJanssonDev/game-studio-client-api --tag v0.3.0
```

It requires Python 3.15 for now. The minimum will be lowered before the first release.

## Build a studio package

This is a complete example for an imaginary studio.

```python
from collections.abc import Mapping
from dataclasses import dataclass
from typing import ClassVar, Self

from game_studio_client_api import (
    GET,
    ApiFacade,
    GameApiError,
    GetEndpoint,
    HttpClient,
    HttpResponse,
    JsonObject,
    Obj,
    StudioCore,
    get_int,
    get_str,
)


# Layer 2: URLs, authentication and errors for the studio.
class ExampleCore(StudioCore[str]):  # the route is a region name such as "eu"
    def __init__(self, api_key: str, http: HttpClient) -> None:
        super().__init__(http)
        self._api_key = api_key

    def build_url(self, route: str, path: str) -> str:
        return f"https://{route}.api.example.com{path}"

    def auth_headers(self) -> Mapping[str, str]:
        return {"Authorization": f"Bearer {self._api_key}"}

    def raise_for_error(self, response: HttpResponse) -> None:
        if not response.ok:
            raise GameApiError(
                f"HTTP {response.status_code}",
                status_code=response.status_code,
                payload=response.payload,
            )


# A model: one frozen dataclass that knows how to read its own JSON.
@dataclass(frozen=True, slots=True)
class Player:
    name: str
    level: int

    @classmethod
    def from_payload(cls, data: JsonObject) -> Self:
        return cls(name=get_str(data, "name"), level=get_int(data, "level"))


# Layer 3: the endpoints, written as data. Define the groups first.
@dataclass(frozen=True, slots=True)
class PlayerEndpoints:
    BASE_URL: ClassVar[str] = "/players"

    GetById: GetEndpoint[str, Player] = GET(str, Obj(Player), "/{player_id}", BASE_URL)


@dataclass(frozen=True, slots=True)
class ExampleEndpoints:
    Players: PlayerEndpoints = PlayerEndpoints()


# Layer 4: one line.
class ExampleApi(ApiFacade[str, ExampleEndpoints]):
    pass


with HttpClient() as http:
    api = ExampleApi(ExampleCore("my-key", http))
    player = api.endpoints.Players.GetById("eu", player_id="7")  # a Player
    print(player.name)
```

To add an endpoint, add a variable to a group. To add a group, add a dataclass and a variable for it in the root.

### Describing an endpoint

```python
GET(route_type, shape, path, base_url)
```

- **`route_type`** is the type of route the endpoint accepts (here `str`; for a studio with platforms and regions, `Region` or `Platform`). The type checker uses it to reject the wrong kind of route.
- **`shape`** says how the JSON becomes a result:

  | Shape | Result | Use it when the response is |
  | --- | --- | --- |
  | `Obj(Player)` | `Player` | one JSON object |
  | `Objs(Player)` | `list[Player]` | an array of objects |
  | `Strs()` | `list[str]` | an array of strings |

  A model only needs a `from_payload(cls, data: JsonObject)` classmethod (the `FromPayload` Protocol).
- **`path`** may contain `{name}` placeholders. `base_url` is put in front of it.

### Calling an endpoint

```python
endpoint(route, path_param=..., query={...})
```

The route comes first. Every `{name}` in the path is a keyword argument, and values are URL-quoted for you. `query` is reserved for the query string. A wrong or missing path argument raises a `TypeError` that names it, but your editor can't check those names ahead of time.

### Rules for the dataclasses

- Every variable needs a default value, because the facade creates the root dataclass with no arguments.
- Use `ClassVar` for constants such as `BASE_URL`.
- Variables that are neither endpoints nor dataclasses are left alone.

Only `GET` exists so far. POST, PUT, PATCH and DELETE will get their own classes when a studio needs them.

## Errors

| Exception | Meaning |
| --- | --- |
| `GameApiError` | base class of everything below |
| `TransportError` | no response at all (timeout, DNS, refused connection) |
| `PayloadError` | the JSON doesn't have the shape the model expects |

Studio packages add their own subclasses, for example one per HTTP status.

## Development

```bash
uv sync
uv run ruff check .
uv run pyright
uv run pytest
```

Tests use `httpx.MockTransport` and never touch the network.
