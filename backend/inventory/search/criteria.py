from dataclasses import dataclass


class SearchTermTooShort(ValueError):
    def __init__(self):
        super().__init__("Enter at least 3 characters to search descriptions.")


class InvalidFilterId(ValueError):
    pass


def parse_id(raw):
    if not raw.isascii() or not raw.isdecimal() or len(raw) > 19:
        raise InvalidFilterId("Filter IDs must be positive integers.")
    value = int(raw)
    if not 0 < value < 2**63: #signed 64 bit in DB
        raise InvalidFilterId("Filter ID is out of range.")
    return value


@dataclass(frozen=True)
class SearchCriteria:
    description: str
    category_id: int | None
    tag_groups: tuple

    @classmethod
    def from_params(cls, params):
        description = params.get("q", "").strip()
        if description and len(description) < 3:
            raise SearchTermTooShort()
        category = params.get("category")
        groups = []
        for raw in params.getlist("tag_group"):
            groups.append(tuple(dict.fromkeys(parse_id(item) for item in raw.split(","))))
        return cls(description, parse_id(category) if category is not None else None, tuple(groups))
