from collections.abc import Mapping

type JsonValue = str | int | float | bool | None | list[JsonValue]  | dict[str, JsonValue]
type JsonObject = dict[str, JsonValue] 

type QueryValue = str | int | float | bool | None 
type QueryParams = Mapping[str, QueryValue] 
