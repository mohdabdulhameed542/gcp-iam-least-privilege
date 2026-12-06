import csv
from io import StringIO
from pathlib import Path

import pytest
from conftest import RESOURCE_A, RESOURCE_B

from gcp_iam_lp.models import BasicRoleFinding
from gcp_iam_lp.report import to_csv, to_markdown


def test_csv_header_rows_and_file(tmp_path: Path) -> None:
    rows = [
        BasicRoleFinding(f"{RESOURCE_A},part", "roles/owner", "user:a@example.com", "user"),
        BasicRoleFinding(RESOURCE_B, "roles/viewer", "allUsers", "allUsers"),
    ]
    path = tmp_path / "findings.csv"

    text = to_csv(rows, path)

    assert list(csv.reader(StringIO(text))) == [
        ["resource", "role", "member", "member_type"],
        [f"{RESOURCE_A},part", "roles/owner", "user:a@example.com", "user"],
        [RESOURCE_B, "roles/viewer", "allUsers", "allUsers"],
    ]
    assert path.read_bytes().decode("utf-8") == text


@pytest.mark.parametrize("prefix", ["=", "+", "-", "@", "\t", "\r"])
def test_csv_neutralizes_formula_prefixes(prefix: str) -> None:
    value = f"{prefix}SUM(A1)"
    rows = [BasicRoleFinding(RESOURCE_A, "roles/owner", value, "user")]

    parsed = list(csv.reader(StringIO(to_csv(rows, None))))

    assert parsed[1][2] == f"'{value}"


def test_markdown_table() -> None:
    rows = [BasicRoleFinding(RESOURCE_A, "roles/editor", "group:team@example.com", "group")]

    lines = to_markdown(rows).strip().splitlines()

    assert len(lines) == 3
    assert all(line.startswith("|") and line.endswith("|") for line in lines)
    cells = [[cell.strip() for cell in line.strip("|").split("|")] for line in lines]
    assert cells[0] == ["resource", "role", "member", "member_type"]
    assert len(cells[1]) == 4
    assert all(cell and set(cell) == {"-"} for cell in cells[1])
    assert cells[2] == [RESOURCE_A, "roles/editor", "group:team@example.com", "group"]


def test_empty_reports() -> None:
    assert to_csv([], None) == ""
    assert to_markdown([]).strip() == "No findings."
