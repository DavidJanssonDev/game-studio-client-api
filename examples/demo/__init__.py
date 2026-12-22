"""A basic demo. Run it from the repo root with:  uv run python -m examples.demo

It talks to a pretend server, so it needs no network and no API key.
"""

from game_studio_client_api import ApiFacade, GameApiError

from . import endpoints, responses
from .fake_server import make_http
from .studio import DemoCore


class DemoApi(ApiFacade[endpoints.DemoEndpoints, responses.DemoEndpoints]):
    """The programmer's whole job: the two dataclasses are the only generics."""


def main() -> None:
    with make_http() as http:
        api = DemoApi(DemoCore("demo-key", http)).endpoints  # a responses.DemoEndpoints

        player = api.Players.GetById("eu", player_id="7")  # a Player
        print(f"GetById  -> {player}")

        everyone = api.Players.GetAll("eu")  # a list[Player]
        print(f"GetAll   -> {[p.name for p in everyone]}")

        created = api.Players.Create("eu", body={"name": "Cy"})  # a Player
        print(f"Create   -> {created}")

        print(f"GetNames -> {api.Items.GetNames('eu')}")  # a list[str]

        try:
            api.Players.GetById("eu", player_id="404")
        except GameApiError as exc:
            print(f"Missing  -> {exc} (status {exc.status_code})")


if __name__ == "__main__":
    main()