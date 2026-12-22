import json

import httpx

from game_studio_client_api import HttpClient

PLAYERS: dict[str, dict[str, str | int]] = {
    "7": {"name": "Ada", "level": 3},
    "8": {"name": "Bo", "level": 5},
}


def respond(request: httpx.Request) -> httpx.Response:
    """A pretend game server, so the demo needs no network and no API key."""
    if request.headers.get("Authorization") != "Bearer demo-key":
        return httpx.Response(401, json={"error": "bad key"})

    path = request.url.path

    if request.method == "GET" and path == "/players":
        return httpx.Response(200, json=list(PLAYERS.values()))
    
    if request.method == "GET" and path.startswith("/players/"):
        player = PLAYERS.get(path.removeprefix("/players/"))
        if player is None:
            return httpx.Response(404, json={"error": "no such player"})
        return httpx.Response(200, json=player)
    
    if request.method == "POST" and path == "/players":
        body: dict[str, str] = json.loads(request.content)
        return httpx.Response(201, json={"name": body["name"], "level": 1})
    
    if request.method == "GET" and path == "/items/names":
        return httpx.Response(200, json=["sword", "shield", "potion"])
    return httpx.Response(404, json={"error": "unknown route"})


def make_http() -> HttpClient:
    return HttpClient(client=httpx.Client(transport=httpx.MockTransport(respond)))