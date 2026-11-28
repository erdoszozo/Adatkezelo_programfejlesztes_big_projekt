import json
from pathlib import Path
from typing import TypeVar


T = TypeVar("T")


def write_json(items: list[T], filepath: str) -> None:
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    records = [item.to_dict() for item in items]
    with path.open("w", encoding="utf-8") as file:
        json.dump(records, file, ensure_ascii=False, indent=2)


def read_json(filepath: str, cls: type[T]) -> list[T]:
    with Path(filepath).open("r", encoding="utf-8") as file:
        records = json.load(file)
    if not isinstance(records, list):
        raise ValueError("JSON root must be a list")
    return [cls(**record) for record in records]