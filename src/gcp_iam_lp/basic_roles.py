from typing import Any

from gcp_iam_lp.models import BasicRoleFinding

BASIC_ROLES = ("roles/owner", "roles/editor", "roles/viewer")


def find_basic_roles(client: Any, scope: str) -> list[BasicRoleFinding]:
    findings: list[BasicRoleFinding] = []
    for role in BASIC_ROLES:
        results = client.search_all_iam_policies(
            request={"scope": scope, "query": f"policy:{role}"}
        )
        for result in results:
            for binding in result.policy.bindings:
                if binding.role != role:
                    continue
                for member in binding.members:
                    member_type = member.split(":", 1)[0]
                    findings.append(BasicRoleFinding(result.resource, role, member, member_type))
    findings.sort(key=lambda f: (f.resource, f.role, f.member))
    return findings
