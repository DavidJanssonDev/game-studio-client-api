# =====================================
#              IMPORTS
# =====================================

from dataclasses import Field, fields, is_dataclass, replace
from types import get_original_bases
from typing import ClassVar, Never, Protocol, TypeGuard, cast, get_args, get_origin

from ..core.studio_core import StudioCore
from ..endpoints.endpoint import Endpoint
from ..endpoints.returns import ReturnsSlot

# =====================================
#              PROTOCOL
# =====================================


class EndpointGroup(Protocol):
    """Any dataclass. This is the bound for the facade's two type arguments."""

    __dataclass_fields__: ClassVar[dict[str, Field[object]]]

# =====================================
#              CLASSES
# =====================================

class ApiFacade[EndpointsT: EndpointGroup, ReturnsT: EndpointGroup]:
    """
    Layer 4: pairs a dataclass of routing with a dataclass of return values.

    The programmer provides exactly two things, as the type arguments:

    1. a dataclass of ``Endpoint`` variables (HTTP method and path), and
    2. a dataclass with the same class names and variable names, whose
       variables are ``Returns`` (what each call returns).

    Both may contain nested dataclasses and every variable needs a default::

        class MyApi(ApiFacade[endpoints.MyEndpoints, responses.MyEndpoints]): ...

    ``MyApi(core).endpoints`` is a ``responses.MyEndpoints`` in which every
    ``Returns`` has been given the ``Endpoint`` with the same name and the
    studio core, so it can be called. Class names and variable names are
    compared when the facade is created. If anything differs it raises one
    ``TypeError`` that lists every difference. Variables that are not
    endpoints, returns or dataclasses are left alone.
    """

    _group_types: ClassVar[tuple[type[EndpointGroup], type[EndpointGroup]] | None] = None
    
    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        for base in get_original_bases(cls):
            if get_origin(base) is ApiFacade:
                args: tuple[object, ...] = get_args(base)
                if len(args) != 2 or not all(_is_group_type(arg) for arg in args):
                    raise TypeError(
                        f"{cls.__name__} must subclass "
                        "ApiFacade[EndpointsDataclass, ReturnsDataclass]"
                    )
                cls._group_types = (
                    cast("type[EndpointGroup]", args[0]),
                    cast("type[EndpointGroup]", args[1]),
                )

    def __init__(self, core: StudioCore[Never]) -> None:
        group_types = type(self)._group_types
        if group_types is None:
            raise TypeError(
                f"{type(self).__name__} must subclass "
                "ApiFacade[EndpointsDataclass, ReturnsDataclass]"
            )
        endpoints_type, returns_type = group_types

        problems: list[str] = []
        bound = _bind(
            _create(endpoints_type),
            _create(returns_type),
            core,
            endpoints_type.__name__,
            problems,
        )
        if problems:
            details = "\n".join(f"  - {problem}" for problem in problems)
            raise TypeError(
                f"The endpoints and returns dataclasses of {type(self).__name__} "
                f"don't match:\n{details}"
            )

        self._core = core
        self.endpoints: ReturnsT = cast("ReturnsT", bound)

# =====================================
#           HELPER FUNCTION
# =====================================


def _is_group_type(value: object) -> bool:
    return isinstance(value, type) and is_dataclass(value)


def _is_group(value: object) -> TypeGuard[EndpointGroup]:
    return is_dataclass(value) and not isinstance(value, type)


def _create(group_type: type[EndpointGroup]) -> EndpointGroup:
    """Create a dataclass with no arguments. Every variable needs a default for this."""
    try:
        return group_type()
    except TypeError as exc:
        raise TypeError(
            f"{group_type.__name__} must give every variable a default value: {exc}"
        ) from exc


def _parts(group: EndpointGroup) -> dict[str, object]:
    """The variables of ``group`` that are endpoints, returns or nested dataclasses."""
    parts: dict[str, object] = {}
    for field in fields(group):
        value: object = getattr(group, field.name)
        if isinstance(value, Endpoint | ReturnsSlot) or _is_group(value):
            parts[field.name] = value
    return parts


def _bind(
    endpoints: EndpointGroup,
    returns: EndpointGroup,
    core: StudioCore[Never],
    where: str,
    problems: list[str],
) -> EndpointGroup:
    """
    Pair the two trees by name. Return ``returns`` with every slot bound to its endpoint.

    Every difference found is added to ``problems`` instead of stopping at the first.
    """
    endpoints_name = type(endpoints).__name__
    returns_name = type(returns).__name__

    if endpoints_name != returns_name:
        problems.append(f"{where}: the class names differ ({endpoints_name} vs {returns_name})")

    endpoint_parts = _parts(endpoints)
    return_parts = _parts(returns)

    for name in sorted(endpoint_parts.keys() - return_parts.keys()):
        problems.append(f"{where}.{name}: in the endpoints, but missing from the returns")

    for name in sorted(return_parts.keys() - endpoint_parts.keys()):
        problems.append(f"{where}.{name}: in the returns, but missing from the endpoints")

    updates: dict[str, object] = {}

    for name, returned in return_parts.items():
        routed = endpoint_parts.get(name)

        if routed is None:
            continue

        here = f"{where}.{name}"

        if isinstance(returned, ReturnsSlot):
            if isinstance(routed, Endpoint):
                updates[name] = returned.bind(routed, core)
            else:
                problems.append(f"{here}: returns has an endpoint, endpoints has a group")

        elif _is_group(returned):
            if _is_group(routed):
                updates[name] = _bind(routed, returned, core, here, problems)
            else:
                problems.append(f"{here}: returns has a group, endpoints has an endpoint")

        else:
            problems.append(f"{here}: a returns variable must be RETURNS(...) or a dataclass")
            
    return replace(returns, **updates)