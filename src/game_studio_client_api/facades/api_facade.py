from dataclasses import Field, fields, is_dataclass, replace
from types import get_original_bases
from typing import ClassVar, Protocol, cast, get_args, get_origin

from ..core.studio_core import StudioCore
from ..endpoints.spec import EndpointSpec


class EndpointGroup(Protocol):
    """Any dataclass. This is the bound for the facade's second type argument."""

    __dataclass_fields__: ClassVar[dict[str, Field[object]]]


class ApiFacade[RouteT, EndpointsT: EndpointGroup]:
    """
    Layer 4: attaches every endpoint of a dataclass to a studio core.

    Describe an API as dataclasses whose variables are endpoints (or other
    such dataclasses), every one with a default value::

        @dataclass(frozen=True, slots=True)
        class AccountEndpoints:
            BASE_URL: ClassVar[str] = "/account/v1"
            GetById: GetEndpoint[str, Account] = GET(str, Obj(Account), "/{id}", BASE_URL)

        @dataclass(frozen=True, slots=True)
        class MyEndpoints:
            Account: AccountEndpoints = AccountEndpoints()

    Then subclass the facade with the route type and the root dataclass::

        class MyApi(ApiFacade[str, MyEndpoints]): ...

    ``MyApi(core).endpoints`` is a ``MyEndpoints`` in which every endpoint,
    however deeply nested, can send requests through ``core``. Variables that
    are neither endpoints nor dataclasses are left alone.
    """

    _endpoints_type: ClassVar[type[EndpointGroup] | None] = None

    def __init_subclass__(cls) -> None:

        super().__init_subclass__()

        for base in get_original_bases(cls):

            if get_origin(base) is ApiFacade:
                endpoints_type: object = get_args(base)[1]

                if not (isinstance(endpoints_type, type) and is_dataclass(endpoints_type)):
                    raise TypeError(f"{cls.__name__}: {endpoints_type!r} must be a dataclass")
                
                cls._endpoints_type = cast("type[EndpointGroup]", endpoints_type)

    def __init__(self, core: StudioCore[RouteT]) -> None:

        endpoints_type = type(self)._endpoints_type

        if endpoints_type is None:
            raise TypeError(
                f"{type(self).__name__} must subclass ApiFacade[RouteT, YourEndpointsDataclass]"
            )
        
        self._core = core
        self.endpoints: EndpointsT = cast(
            "EndpointsT", _bind_group(_create(endpoints_type), core)
        )


def _create(group_type: type[EndpointGroup]) -> EndpointGroup:
    """Create the root dataclass. Every variable needs a default for this to work."""
    try:
        return group_type()
    except TypeError as exc:
        raise TypeError(
            f"{group_type.__name__} must give every variable a default value: {exc}"
        ) from exc


def _bind_group[RouteT](group: EndpointGroup, core: StudioCore[RouteT]) -> EndpointGroup:
    """Return a copy of ``group`` in which every endpoint, at any depth, is bound to ``core``."""

    updates: dict[str, object] = {}

    for field in fields(group):
        value: object = getattr(group, field.name)

        if isinstance(value, EndpointSpec):
            updates[field.name] = cast("EndpointSpec[RouteT]", value).bind(core)
            
        elif is_dataclass(value) and not isinstance(value, type):
            updates[field.name] = _bind_group(cast("EndpointGroup", value), core)

    return replace(group, **updates)