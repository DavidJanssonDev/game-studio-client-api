"""What an endpoint returns: how a JSON response becomes a typed result."""

# =====================================
#              IMPORTS
# =====================================


from dataclasses import dataclass
from typing import Protocol, Self

from ..exceptions import PayloadError
from ..json_types import JsonObject, JsonValue

# =====================================
#             PROTOCOL
# =====================================


class FromPayload(Protocol):
    """A model that can build itself from a JSON object (your dataclasses already do)."""

    @classmethod
    def from_payload(cls, data: JsonObject) -> Self: ...


class ResponseShape[ResultT](Protocol):
    """Turns a parsed JSON response into a ``ResultT``."""

    def parse(self, payload: JsonValue) -> ResultT: ...

# =====================================
#           JSON OBJECTS
# =====================================


@dataclass(frozen=True, slots=True)
class Obj[ModelT: FromPayload]:
    """The response is one JSON object, built into a ``ModelT``."""

    model: type[ModelT]

    def parse(self, payload: JsonValue) -> ModelT:
        if not isinstance(payload, dict):
            raise PayloadError("Expected a JSON object", payload=payload)
        return self.model.from_payload(payload)


@dataclass(frozen=True, slots=True)
class Objs[ModelT: FromPayload]:
    """The response is a JSON array of objects, each built into a ``ModelT``."""

    model: type[ModelT]

    def parse(self, payload: JsonValue) -> list[ModelT]:
        if not isinstance(payload, list):
            raise PayloadError("Expected a JSON array", payload=payload)
        models: list[ModelT] = []
        for item in payload:
            if not isinstance(item, dict):
                raise PayloadError("Expected every array item to be an object", payload=payload)
            models.append(self.model.from_payload(item))
        return models

@dataclass(frozen=True, slots=True)
class Strs:
    """The response is a JSON array of strings."""

    def parse(self, payload: JsonValue) -> list[str]:
        if not isinstance(payload, list):
            raise PayloadError("Expected a JSON array", payload=payload)
        strings: list[str] = []
        for item in payload:
            if not isinstance(item, str):
                raise PayloadError("Expected every array item to be a string", payload=payload)
            strings.append(item)
        return strings
