from collections.abc import Callable

from ..core.studio_core import StudioCore
from ..http.exceptions import PayloadError
from ..json_types import JsonObject, QueryParams


class Endpoint[RouteT]:
    """
    Layer 3: one API area (account, summoner, match...).

    Fetches JSON through the core and adapts it into a typed model.
    """

    def __init__(self, core: StudioCore[RouteT]) -> None:
        self._core = core

    def _get_object[ModelT](
        self,
        route: RouteT,
        path: str,
        adapt: Callable[[JsonObject], ModelT],
        params: QueryParams | None = None,
    ) -> ModelT:
        payload = self._core.get(route, path, params)
        if not isinstance(payload, dict):
            raise PayloadError("Expected a JSON object", payload=payload)
        return adapt(payload)

    def _get_objects[ModelT](
        self,
        route: RouteT,
        path: str,
        adapt: Callable[[JsonObject], ModelT],
        params: QueryParams | None = None,
    ) -> list[ModelT]:
        payload = self._core.get(route, path, params)
        if not isinstance(payload, list):
            raise PayloadError("Expected a JSON array", payload=payload)

        models: list[ModelT] = []
        for item in payload:
            if not isinstance(item, dict):
                raise PayloadError(
                    "Expected every array item to be an object", payload=payload
                )
            models.append(adapt(item))
        return models

    def _get_strings(
        self,
        route: RouteT,
        path: str,
        params: QueryParams | None = None,
    ) -> list[str]:
        payload = self._core.get(route, path, params)
        if not isinstance(payload, list):
            raise PayloadError("Expected a JSON array", payload=payload)
        strings: list[str] = []
        for item in payload:
            if not isinstance(item, str):
                raise PayloadError(
                    "Expected every array item to be a string", payload=payload
                )
            strings.append(item)
        return strings
