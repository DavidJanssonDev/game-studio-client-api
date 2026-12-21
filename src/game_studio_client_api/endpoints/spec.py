from abc import ABC, abstractmethod
from typing import Self

from ..core.studio_core import StudioCore


class EndpointSpec[RouteT](ABC):
    """
    Anything an ``ApiFacade`` can attach to a studio core.

    An endpoint is created without a core (as a default value in a dataclass).
    The facade calls ``bind`` to get a copy that can send requests.
    """

    __slots__ = ()

    @abstractmethod
    def bind(self, core: StudioCore[RouteT]) -> Self:
        """Return a copy of this endpoint that sends its requests through ``core``."""