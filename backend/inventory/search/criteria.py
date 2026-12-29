from dataclasses import dataclass


def parse_id(raw):
    if not raw.isascii() or not raw.isdecimal() or len(raw) > 19:
        raise ValueError("Filter IDs must be positive integers.")
    value = int(raw)
    if not 0 < value < 2**63:
        raise ValueError("Filter ID is out of range.")
    return value


@dataclass(frozen=True)
class SearchCriteria:
    description: str
    category_id: int | None
    tag_groups: tuple

    @classmethod
    def from_params(cls, params):
        category = params.get("category")
        groups = []
        for raw in params.getlist("tag_group"):
            groups.append(tuple(dict.fromkeys(parse_id(item) for item in raw.split(","))))
        return cls(params.get("q", "").strip(), parse_id(category) if category is not None else None, tuple(groups))
