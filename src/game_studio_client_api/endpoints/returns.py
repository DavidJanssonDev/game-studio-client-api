"""The return half of an endpoint: what a call returns, and the call itself."""

# =====================================
#              IMPORTS
# =====================================

from abc import ABC, abstractmethod
from dataclasses import dataclass, replace
from typing import Never, Self, cast

from ..core.studio_core import StudioCore
from ..json_types import JsonValue, QueryParams
from .endpoint import Endpoint
from .paths import PathValue, fill_path
from .shapes import ResponseShape

# =====================================
#              CLASSES
# =====================================

class ReturnsSlot(ABC):
    """Non-generic base of ``Returns``, so the facade can find every slot in a dataclass."""

    __slots__ = ()

    @abstractmethod
    def bind(self, endpoint: Endpoint, core: StudioCore[Never]) -> Self:
        """Return a copy that sends ``endpoint`` through ``core``."""


@dataclass(frozen=True, slots=True)
class Returns[RouteT, ResultT](ReturnsSlot):
    """
    What an endpoint returns, and the callable you use once the facade has bound it.

    ``RouteT`` is the type of route the call accepts (for example only a region)
    and ``ResultT`` is what a call returns. Create one with ``RETURNS(...)``::

        GetById: Returns[str, Player] = RETURNS(str, Obj(Player))

    After the facade has paired it with the ``Endpoint`` of the same name::

        player = api.Players.GetById("eu", player_id="7")

    The route comes first. Every ``{name}`` in the path is a keyword argument.
    ``query`` and ``body`` are reserved for the query string and the JSON body.
    """

    shape: ResponseShape[ResultT]
    endpoint: Endpoint | None = None
    core: StudioCore[RouteT] | None = None

    def bind(self, endpoint: Endpoint, core: StudioCore[Never]) -> Self:
        return replace(self, endpoint=endpoint, core=cast("StudioCore[RouteT]", core))

    def __call__(
        self,
        route: RouteT,
        *,
        query: QueryParams | None = None,
        body: JsonValue = None,
        **path_params: PathValue,
    ) -> ResultT:
        if self.core is None or self.endpoint is None:
            raise RuntimeError(
                "This endpoint isn't bound to a studio core. "
                "Use the .endpoints of an ApiFacade, or call .bind(endpoint, core) first."
            )
        payload = self.core.request(
            self.endpoint.method,
            route,
            fill_path(self.endpoint.path, path_params),
            params=query,
            json=body,
        )
        return self.shape.parse(payload)

# =====================================
#          ENDPOINT RETURN
# =====================================

def RETURNS[RouteT, ResultT](
    route: type[RouteT],
    shape: ResponseShape[ResultT],
) -> Returns[RouteT, ResultT]:
    """
    Describe what an endpoint returns.

    ``route`` is the type of route the endpoint accepts. It is only used by the
    type checker, so a call with the wrong kind of route is an error.
    ``shape`` says how the JSON becomes a result: ``Obj(Model)``, ``Objs(Model)``
    or ``Strs()``.
    """
    return Returns(shape=shape)