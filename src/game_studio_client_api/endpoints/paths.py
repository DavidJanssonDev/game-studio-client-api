# =====================================
#              IMPORTS
# =====================================

import re
from collections.abc import Mapping
from urllib.parse import quote

# =====================================
#              TYPES
# =====================================

# A value that can be put into a path, e.g. a PUUID or a match number.
type PathValue = str | int

# =====================================
#              GENERALS
# =====================================

_PLACEHOLDER = re.compile(r"\{(\w+)\}")

# =====================================
#              METHODS
# =====================================

def fill_path(template: str, values: Mapping[str, PathValue]) -> str:
    """
    Replace every ``{name}`` in ``template`` with the matching value, URL-quoted.

    Raises:
        TypeError: If a placeholder has no value, or a value has no placeholder.
    """

    expected = set(_PLACEHOLDER.findall(template))
    given = set(values)
    
    if expected != given:
        problems: list[str] = []
        
        if expected - given:
            problems.append(f"missing {sorted(expected - given)}")
        
        if given - expected:
            problems.append(f"unexpected {sorted(given - expected)}")
        
        raise TypeError(f"Path {template!r}: {', '.join(problems)}")

    def replace(match: re.Match[str]) -> str:
        return quote(str(values[match.group(1)]), safe="")

    return _PLACEHOLDER.sub(replace, template)