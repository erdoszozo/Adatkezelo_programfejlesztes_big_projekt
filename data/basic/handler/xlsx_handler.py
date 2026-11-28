from pathlib import Path
from typing import TypeVar

from openpyxl import Workbook, load_workbook


T = TypeVar("T")


def write_xlsx(sheets: dict[str, list[T]], filepath: str) -> None:
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    workbook = Workbook()
    workbook.remove(workbook.active)

    for sheet_name, items in sheets.items():
        sheet = workbook.create_sheet(title=sheet_name)
        if not items:
            continue
        field_names = list(items[0].to_dict().keys())
        sheet.append(field_names)
        for item in items:
            sheet.append(list(item.to_dict().values()))

    workbook.save(path)


def read_xlsx(filepath: str, sheet_name: str, cls: type[T]) -> list[T]:
    workbook = load_workbook(filepath, read_only=True)
    sheet = workbook[sheet_name]
    rows = sheet.iter_rows(values_only=True)
    headers = next(rows, None)
    if headers is None:
        workbook.close()
        return []

    result: list[T] = []
    for values in rows:
        record = dict(zip(headers, values))
        result.append(cls(**record))
    workbook.close()
    return result