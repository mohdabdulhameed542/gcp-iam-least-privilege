import argparse
import sys
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from google.api_core.exceptions import GoogleAPICallError

from gcp_iam_lp import basic_roles, clients, recommendations, report, sa_keys

FINDINGS_EXIT_CODE = 3


class _Arguments(argparse.Namespace):
    command: str
    format: str = "md"
    output: Path | None = None
    fail_on_findings: bool = False
    scope: str
    project: str
    mark_claimed: str | None
    etag: str | None


def _add_report_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--format", choices=("csv", "md"), default=argparse.SUPPRESS)
    parser.add_argument("--output", type=Path, default=argparse.SUPPRESS)
    parser.add_argument(
        "--fail-on-findings",
        action="store_true",
        default=argparse.SUPPRESS,
        help="Exit with status 3 if the report contains findings.",
    )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    _add_report_options(parser)
    commands = parser.add_subparsers(dest="command", required=True)

    roles = commands.add_parser("basic-roles")
    roles.add_argument("--scope", required=True)
    _add_report_options(roles)

    keys = commands.add_parser("sa-keys")
    keys.add_argument("--project", required=True)
    _add_report_options(keys)

    recs = commands.add_parser("recommendations")
    recs.add_argument("--project", required=True)
    recs.add_argument("--mark-claimed")
    recs.add_argument("--etag")
    _add_report_options(recs)
    return parser


def _write_report(rows: Sequence[object], output_format: str, output: Path | None) -> None:
    if output_format == "csv":
        text = report.to_csv(rows, output)
        if output is None:
            sys.stdout.write(text)
    else:
        text = report.to_markdown(rows)
        if output is None:
            print(text)
        else:
            output.write_text(f"{text}\n", encoding="utf-8")


def main(
    argv: Sequence[str] | None = None,
    *,
    asset: Callable[[], Any] = clients.asset_client,
    iam: Callable[[], Any] = clients.iam_client,
    recommender: Callable[[], Any] = clients.recommender_client,
    now: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> int:
    parser = _parser()
    args = _Arguments()
    parser.parse_args(argv, namespace=args)

    rows: Sequence[object]
    try:
        if args.command == "basic-roles":
            rows = basic_roles.find_basic_roles(asset(), args.scope)
        elif args.command == "sa-keys":
            rows = sa_keys.find_user_managed_keys(iam(), args.project, now())
        else:
            name, etag = args.mark_claimed, args.etag
            if (name is None) != (etag is None):
                parser.error("--mark-claimed and --etag must be supplied together")
            client = recommender()
            if name is not None and etag is not None:
                recommendations.mark_claimed(client, name, etag)
            rows = recommendations.list_summaries(client, args.project)
    except GoogleAPICallError as error:
        print(f"error: {error.message}", file=sys.stderr)
        return 1

    _write_report(rows, args.format, args.output)
    if args.fail_on_findings and rows:
        return FINDINGS_EXIT_CODE
    return 0
