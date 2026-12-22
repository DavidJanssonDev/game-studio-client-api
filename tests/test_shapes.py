from dataclasses import dataclass
from typing import Self

import pytest

from game_studio_client_api import JsonObject, Obj, Objs, PayloadError, Strs, get_str


@dataclass(frozen=True, slots=True)
class Item:
    name: str

    @classmethod
    def from_payload(cls, data: JsonObject) -> Self:
        return cls(name=get_str(data, "name"))


def test_obj_builds_a_model() -> None:
    assert Obj(Item).parse({"name": "a"}) == Item("a")


def test_obj_rejects_anything_but_an_object() -> None:
    with pytest.raises(PayloadError, match="object"):
        Obj(Item).parse([])


def test_objs_builds_a_list_of_models() -> None:
    assert Objs(Item).parse([{"name": "a"}, {"name": "b"}]) == [Item("a"), Item("b")]


def test_objs_rejects_anything_but_an_array() -> None:
    with pytest.raises(PayloadError, match="array"):
        Objs(Item).parse({"name": "a"})


def test_objs_rejects_items_that_are_not_objects() -> None:
    with pytest.raises(PayloadError, match="object"):
        Objs(Item).parse([{"name": "a"}, 5])


def test_strs_returns_a_list_of_strings() -> None:
    assert Strs().parse(["a", "b"]) == ["a", "b"]


def test_strs_rejects_other_shapes() -> None:
    with pytest.raises(PayloadError, match="array"):
        Strs().parse("a")
    with pytest.raises(PayloadError, match="string"):
        Strs().parse([1, 2])