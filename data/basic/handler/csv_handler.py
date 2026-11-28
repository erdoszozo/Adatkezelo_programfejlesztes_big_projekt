import csv
from dataclasses import fields
from pathlib import Path
from typing import TypeVar


T = TypeVar("T")


def write_csv(items: list[T], filepath: str) -> None:
    if not items:
        raise ValueError("Cannot write an empty CSV file")

    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    field_names = [field.name for field in fields(items[0])]
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=field_names)
        writer.writeheader()
        writer.writerows(item.to_dict() for item in items)


def read_csv(filepath: str, cls: type[T]) -> list[T]:
    with Path(filepath).open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            return []

        result: list[T] = []
        for row in reader:
            converted = {}
            for field in fields(cls):
                value = row[field.name]
                if field.type is bool:
                    converted[field.name] = value.lower() in {"true", "1", "yes"}
                elif field.type is int:
                    converted[field.name] = int(value)
                elif field.type is float:
                    converted[field.name] = float(value)
                else:
                    converted[field.name] = value
            result.append(cls(**converted))
        return result