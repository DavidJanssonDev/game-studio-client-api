"""Helpers for reading typed values out of a JSON object.

Models use these in ``from_payload`` instead of indexing the dictionary
directly. If a field is missing or has the wrong type, they raise
``PayloadError`` with the field name, so a changed API response fails with a
clear message instead of a confusing error later.
"""

# =====================================
#              IMPORTS
# =====================================

from .exceptions import PayloadError
from .json_types import JsonObject

# =====================================
#              METHODS
# =====================================


def get_str(data: JsonObject, key: str) -> str:
    """Return the string stored at ``key``, or raise ``PayloadError``."""
    value = data.get(key)
    if not isinstance(value, str):
        raise PayloadError(f"Expected '{key}' to be a string", payload=data)
    return value


def get_int(data: JsonObject, key: str) -> int:
    """Return the integer stored at ``key``, or raise ``PayloadError``."""
    value = data.get(key)
    # bool is a subclass of int in Python, so it has to be rejected explicitly.
    if isinstance(value, bool) or not isinstance(value, int):
        raise PayloadError(f"Expected '{key}' to be an integer", payload=data)
    return value


def get_bool(data: JsonObject, key: str) -> bool:
    """Return the boolean stored at ``key``, or raise ``PayloadError``."""
    value = data.get(key)
    if not isinstance(value, bool):
        raise PayloadError(f"Expected '{key}' to be a boolean", payload=data)
    return value


def get_object(data: JsonObject, key: str) -> JsonObject:
    """Return the nested JSON object stored at ``key``, or raise ``PayloadError``."""
    value = data.get(key)
    if not isinstance(value, dict):
        raise PayloadError(f"Expected '{key}' to be an object", payload=data)
    return value


def get_objects(data: JsonObject, key: str) -> list[JsonObject]:
    """Return the array of JSON objects stored at ``key``, or raise ``PayloadError``."""
    value = data.get(key)
    if not isinstance(value, list):
        raise PayloadError(f"Expected '{key}' to be an array", payload=data)
    objects: list[JsonObject] = []
    for item in value:
        if not isinstance(item, dict):
            raise PayloadError(f"Expected every item in '{key}' to be an object", payload=data)
        objects.append(item)
    return objects