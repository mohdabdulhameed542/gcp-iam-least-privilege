from conftest import ACCOUNT_A, ACCOUNT_B, KEY_A, KEY_B, NOW, PROJECT, SCOPE, FakeIam

from gcp_iam_lp.models import KeyFinding
from gcp_iam_lp.sa_keys import find_user_managed_keys


def test_find_user_managed_keys_reports_whole_days_and_expiry(fake_iam: FakeIam) -> None:
    findings = find_user_managed_keys(fake_iam, PROJECT, NOW)

    assert sorted(findings, key=lambda finding: finding.key_name) == [
        KeyFinding("audit@example.com", KEY_A, 2, expires=False, disabled=False),
        KeyFinding("report@example.com", KEY_B, 0, expires=True, disabled=True),
    ]


def test_find_user_managed_keys_requests_only_user_managed_keys(fake_iam: FakeIam) -> None:
    find_user_managed_keys(fake_iam, PROJECT, NOW)

    assert fake_iam.account_requests == [{"name": SCOPE}]
    assert fake_iam.key_requests == [
        {"name": ACCOUNT_A, "key_types": ["USER_MANAGED"]},
        {"name": ACCOUNT_B, "key_types": ["USER_MANAGED"]},
    ]
