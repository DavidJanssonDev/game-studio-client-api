import pytest

from game_studio_client_api import (
    JsonObject,
    PayloadError,
    get_bool,
    get_int,
    get_object,
    get_objects,
    get_str,
)

def test_get_str() -> None:
    assert get_str({"name": "Ada"}, "name") == "Ada"


def test_get_str_rejects_wrong_type_and_missing_key() -> None:
    with pytest.raises(PayloadError, match="name"):
        get_str({"name": 5}, "name")
    with pytest.raises(PayloadError, match="name"):
        get_str({}, "name")


def test_get_int() -> None:
    assert get_int({"level": 3}, "level") == 3


def test_get_int_rejects_bool_and_text() -> None:
    with pytest.raises(PayloadError, match="level"):
        get_int({"level": True}, "level")
    with pytest.raises(PayloadError, match="level"):
        get_int({"level": "3"}, "level")


def test_get_bool() -> None:
    assert get_bool({"win": True}, "win") is True
    assert get_bool({"win": False}, "win") is False


def test_get_bool_rejects_numbers() -> None:
    with pytest.raises(PayloadError, match="win"):
        get_bool({"win": 1}, "win")


def test_get_object() -> None:
    assert get_object({"info": {"a": 1}}, "info") == {"a": 1}


def test_get_object_rejects_arrays() -> None:
    with pytest.raises(PayloadError, match="info"):
        get_object({"info": [1]}, "info")


def test_get_objects() -> None:
    data: JsonObject = {"items": [{"id": 1}, {"id": 2}]}

    assert get_objects(data, "items") == [{"id": 1}, {"id": 2}]


def test_get_objects_rejects_non_objects() -> None:
    with pytest.raises(PayloadError, match="items"):
        get_objects({"items": [{"id": 1}, 5]}, "items")
    with pytest.raises(PayloadError, match="items"):
        get_objects({"items": {"id": 1}}, "items")