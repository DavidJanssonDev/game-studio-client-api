from dataclasses import dataclass, replace
from typing import Self

from ..core.studio_core import StudioCore
from ..json_types import QueryParams
from .paths import PathValue, fill_path
from .shapes import ResponseShape
from .spec import EndpointSpec


@dataclass(frozen=True, slots=True)
class GetEndpoint[RouteT, ResultT](EndpointSpec[RouteT]):
    """A GET endpoint: a path template and what its response becomes.

    ``RouteT`` is the type of route it accepts (for example only a region) and
    ``ResultT`` is what a call returns. Call a bound endpoint like a function::

        account = endpoints.Account.GetByPuuid(Region.EUROPE, puuid="abc")
        ids = endpoints.Match.GetIds(Region.EUROPE, puuid="abc", query={"count": 5})

    The route comes first. Every ``{name}`` in the path is a keyword argument
    (``query`` is reserved for the query string).
    """

    shape: ResponseShape[ResultT]
    path: str
    core: StudioCore[RouteT] | None = None

    def bind(self, core: StudioCore[RouteT]) -> Self:
        return replace(self, core=core)

    def __call__(
        self,
        route: RouteT,
        *,
        query: QueryParams | None = None,
        **path_params: PathValue,
    ) -> ResultT:
        if self.core is None:
            raise RuntimeError(
                f"Endpoint {self.path!r} isn't bound to a studio core. "
                "Use the .endpoints of an ApiFacade, or call .bind(core) first."
            )
        payload = self.core.get(route, fill_path(self.path, path_params), query)
        return self.shape.parse(payload)


def GET[RouteT, ResultT](
    route: type[RouteT],
    shape: ResponseShape[ResultT],
    path: str,
    base_url: str = "",
) -> GetEndpoint[RouteT, ResultT]:
    """Describe a GET endpoint. ``base_url`` is put in front of ``path``.

    ``route`` says which type of route the endpoint accepts. It is only used by
    the type checker, so a call with the wrong kind of route is an error::

        GetByPuuid: GetEndpoint[Region, Account] = GET(
            Region, Obj(Account), "/by-puuid/{puuid}", BASE_URL
        )
    """
    return GetEndpoint(shape=shape, path=f"{base_url}{path}")