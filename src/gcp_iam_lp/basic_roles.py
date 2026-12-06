from typing import Any

from gcp_iam_lp.models import BasicRoleFinding

BASIC_ROLES = ("roles/owner", "roles/editor", "roles/viewer")


def _member_type(member: str) -> str:
    kind, _, rest = member.partition(":")
    if kind == "deleted" and rest:
        return f"deleted:{rest.partition(':')[0]}"
    return kind


def find_basic_roles(client: Any, scope: str) -> list[BasicRoleFinding]:
    findings: list[BasicRoleFinding] = []
    for role in BASIC_ROLES:
        results = client.search_all_iam_policies(request={"scope": scope, "query": f"roles:{role}"})
        for result in results:
            for binding in result.policy.bindings:
                if binding.role != role:
                    continue
                for member in binding.members:
                    member_type = _member_type(member)
                    findings.append(BasicRoleFinding(result.resource, role, member, member_type))
    findings.sort(key=lambda f: (f.resource, f.role, f.member))
    return findings
