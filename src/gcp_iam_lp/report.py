import csv
import io
from collections.abc import Sequence
from dataclasses import fields, is_dataclass
from pathlib import Path


def _names(row: object) -> list[str]:
    if not is_dataclass(row) or isinstance(row, type):
        raise TypeError("rows must be dataclass instances")
    return [f.name for f in fields(row)]


_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def _cell(value: object) -> str:
    if isinstance(value, tuple | list):
        return "; ".join(str(v) for v in value)
    return str(value)


def _csv_cell(value: object) -> str:
    text = _cell(value)
    if text.startswith(_FORMULA_PREFIXES):
        return f"'{text}"
    return text


def to_csv(rows: Sequence[object], path: Path | None) -> str:
    buffer = io.StringIO()
    if rows:
        names = _names(rows[0])
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(names)
        for row in rows:
            writer.writerow([_csv_cell(getattr(row, name)) for name in names])
    text = buffer.getvalue()
    if path is not None:
        path.write_text(text, encoding="utf-8", newline="")
    return text


def _md_cell(value: object) -> str:
    return _cell(value).replace("|", "\\|").replace("\n", " ")


def to_markdown(rows: Sequence[object]) -> str:
    if not rows:
        return "No findings."
    names = _names(rows[0])
    lines = [
        "| " + " | ".join(names) + " |",
        "| " + " | ".join("---" for _ in names) + " |",
    ]
    for row in rows:
        cells = [_md_cell(getattr(row, name)) for name in names]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)
