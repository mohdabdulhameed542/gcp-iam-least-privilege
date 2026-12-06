from datetime import datetime
from typing import Any

from gcp_iam_lp.models import KeyFinding


def find_user_managed_keys(client: Any, project: str, now: datetime) -> list[KeyFinding]:
    findings: list[KeyFinding] = []
    accounts = client.list_service_accounts(request={"name": f"projects/{project}"})
    for account in accounts:
        response = client.list_service_account_keys(
            request={"name": account.name, "key_types": ["USER_MANAGED"]}
        )
        for key in response.keys:
            findings.append(
                KeyFinding(
                    service_account=account.email,
                    key_name=key.name,
                    age_days=(now - key.valid_after_time).days,
                    expires=key.valid_before_time.year < 9999,
                    disabled=bool(key.disabled),
                )
            )
    return findings
