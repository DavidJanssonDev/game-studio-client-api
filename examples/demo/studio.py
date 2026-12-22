from collections.abc import Mapping

from game_studio_client_api import GameApiError, HttpClient, HttpResponse, StudioCore


class DemoCore(StudioCore[str]):
    """Layer 2 for the pretend studio: the route is a region such as "eu"."""

    def __init__(self, api_key: str, http: HttpClient) -> None:
        super().__init__(http)
        self._api_key = api_key

    def build_url(self, route: str, path: str) -> str:
        return f"https://{route}.demo-games.test{path}"

    def auth_headers(self) -> Mapping[str, str]:
        return {"Authorization": f"Bearer {self._api_key}"}

    def raise_for_error(self, response: HttpResponse) -> None:
        if not response.ok:
            raise GameApiError(
                f"HTTP {response.status_code}",
                status_code=response.status_code,
                payload=response.payload,
            )