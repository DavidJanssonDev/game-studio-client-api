from ..core.studio_core import StudioCore


class GameClient[RouteT]:
    """Layer 4: one game's client. Subclasses attach their endpoints."""

    def __init__(self, core: StudioCore[RouteT]) -> None:
        self._core = core
