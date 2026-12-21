import pytest

from game_studio_client_api.endpoints.paths import fill_path


def test_fills_every_placeholder() -> None:
    assert fill_path("/a/{x}/b/{y}", {"x": "1", "y": 2}) == "/a/1/b/2"


def test_values_are_url_quoted() -> None:
    assert fill_path("/names/{name}", {"name": "a b/c"}) == "/names/a%20b%2Fc"


def test_a_path_without_placeholders_is_unchanged() -> None:
    assert fill_path("/me", {}) == "/me"


def test_a_missing_value_is_rejected() -> None:
    with pytest.raises(TypeError, match="puuid"):
        fill_path("/p/{puuid}", {})


def test_an_unexpected_value_is_rejected() -> None:
    with pytest.raises(TypeError, match="extra"):
        fill_path("/p", {"extra": "x"})