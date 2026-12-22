"""Type aliases for JSON data, so the rest of the code never needs ``Any``."""

# =====================================
#              IMPORTS
# =====================================

from collections.abc import Mapping

# =====================================
#         JSON TYPES
# =====================================

# Anything json.loads can return.
type JsonValue = str | int | float | bool | None | list[JsonValue]  | dict[str, JsonValue]

# A JSON object, i.e. what a model's ``from_payload`` receives.
type JsonObject = dict[str, JsonValue] 

# Values allowed in a URL query string, e.g. ``query={"count": 5}``.
type QueryValue = str | int | float | bool | None 
type QueryParams = Mapping[str, QueryValue] 
