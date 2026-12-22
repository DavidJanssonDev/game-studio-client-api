
# =====================================
#              IMPORTS
# =====================================


from enum import StrEnum

# =====================================
#         HTTP METHODS ENUM
# =====================================


class HttpMethod(StrEnum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"
    HEAD = "HEAD"
    OPTIONS = "OPTIONS"