import csv
from io import StringIO
from pathlib import Path

import pytest
from conftest import (
    ETAG,
    KEY_A,
    NOW,
    PARENT,
    PROJECT,
    RECOMMENDATION,
    RESOURCE_A,
    SCOPE,
    FakeAsset,
    FakeIam,
    FakeRecommender,
)
from google.api_core.exceptions import PermissionDenied

from gcp_iam_lp.cli import main


def test_basic_roles_prints_csv(fake_asset: FakeAsset, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--format", "csv", "basic-roles", "--scope", SCOPE], asset=lambda: fake_asset) == 0

    rows = list(csv.reader(StringIO(capsys.readouterr().out)))
    assert rows[0] == ["resource", "role", "member", "member_type"]
    assert [RESOURCE_A, "roles/editor", "group:team@example.com", "group"] in rows[1:]
    assert len(rows) == 6


def test_sa_keys_writes_report(
    fake_iam: FakeIam, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "keys.md"

    assert (
        main(
            ["--output", str(path), "sa-keys", "--project", PROJECT],
            iam=lambda: fake_iam,
            now=lambda: NOW,
        )
        == 0
    )

    report = path.read_text(encoding="utf-8")
    assert "age_days" in report
    audit_line = next(line for line in report.splitlines() if KEY_A in line)
    assert [cell.strip() for cell in audit_line.strip().strip("|").split("|")][:3] == [
        "audit@example.com",
        KEY_A,
        "2",
    ]
    assert capsys.readouterr().out == ""


def test_fail_on_findings_exits_three_after_writing_report(
    fake_iam: FakeIam, tmp_path: Path
) -> None:
    path = tmp_path / "keys.md"

    assert (
        main(
            ["sa-keys", "--project", PROJECT, "--fail-on-findings", "--output", str(path)],
            iam=lambda: fake_iam,
            now=lambda: NOW,
        )
        == 3
    )
    assert KEY_A in path.read_text(encoding="utf-8")


def test_fail_on_findings_exits_zero_for_empty_report(capsys: pytest.CaptureFixture[str]) -> None:
    client = FakeRecommender([])

    assert (
        main(
            ["--fail-on-findings", "recommendations", "--project", PROJECT],
            recommender=lambda: client,
        )
        == 0
    )
    assert capsys.readouterr().out.strip() == "No findings."


def test_recommendations_prints_report_without_marking(
    fake_recommender: FakeRecommender, capsys: pytest.CaptureFixture[str]
) -> None:
    assert (
        main(
            ["recommendations", "--project", PROJECT],
            recommender=lambda: fake_recommender,
        )
        == 0
    )

    report = capsys.readouterr().out
    assert RECOMMENDATION in report
    assert "user:a@example.com roles/owner" in report
    assert fake_recommender.list_requests == [{"parent": PARENT}]
    assert fake_recommender.mark_requests == []


def test_recommendations_marks_when_requested(fake_recommender: FakeRecommender) -> None:
    assert (
        main(
            [
                "recommendations",
                "--project",
                PROJECT,
                "--mark-claimed",
                RECOMMENDATION,
                "--etag",
                ETAG,
            ],
            recommender=lambda: fake_recommender,
        )
        == 0
    )

    assert fake_recommender.mark_requests == [{"name": RECOMMENDATION, "etag": ETAG}]


@pytest.mark.parametrize("options", [("--mark-claimed", RECOMMENDATION), ("--etag", ETAG)])
def test_recommendations_requires_mark_claimed_and_etag_together(
    fake_recommender: FakeRecommender, options: tuple[str, str]
) -> None:
    try:
        status = main(
            ["recommendations", "--project", PROJECT, *options],
            recommender=lambda: fake_recommender,
        )
    except SystemExit as error:
        assert error.code == 2
    else:
        assert status == 2

    assert fake_recommender.mark_requests == []


def test_api_error_prints_message_and_returns_one(capsys: pytest.CaptureFixture[str]) -> None:
    class Denied:
        def search_all_iam_policies(self, *, request: dict[str, object]) -> list[object]:
            raise PermissionDenied(  # type: ignore[no-untyped-call]
                "caller lacks cloudasset.assets.searchAllIamPolicies"
            )

    assert main(["basic-roles", "--scope", SCOPE], asset=Denied) == 1

    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "error: caller lacks cloudasset.assets.searchAllIamPolicies\n"
