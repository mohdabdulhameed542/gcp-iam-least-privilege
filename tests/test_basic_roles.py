from conftest import RESOURCE_A, RESOURCE_B, SCOPE, FakeAsset, binding, policy

from gcp_iam_lp.basic_roles import find_basic_roles
from gcp_iam_lp.models import BasicRoleFinding


def test_find_basic_roles_filters_bindings_and_sorts_members(fake_asset: FakeAsset) -> None:
    assert find_basic_roles(fake_asset, SCOPE) == [
        BasicRoleFinding(RESOURCE_A, "roles/editor", "group:team@example.com", "group"),
        BasicRoleFinding(RESOURCE_A, "roles/owner", "allUsers", "allUsers"),
        BasicRoleFinding(RESOURCE_A, "roles/owner", "user:z@example.com", "user"),
        BasicRoleFinding(
            RESOURCE_A, "roles/viewer", "serviceAccount:audit@example.com", "serviceAccount"
        ),
        BasicRoleFinding(RESOURCE_B, "roles/owner", "user:a@example.com", "user"),
    ]
    assert fake_asset.requests == [
        {"scope": SCOPE, "query": "roles:roles/owner"},
        {"scope": SCOPE, "query": "roles:roles/editor"},
        {"scope": SCOPE, "query": "roles:roles/viewer"},
    ]


def test_deleted_members_report_underlying_type() -> None:
    client = FakeAsset(
        {
            "roles:roles/owner": [
                policy(
                    RESOURCE_A,
                    binding(
                        "roles/owner",
                        "deleted:user:gone@example.com?uid=123",
                        "deleted:serviceAccount:old@example.com?uid=456",
                    ),
                )
            ],
            "roles:roles/editor": [],
            "roles:roles/viewer": [],
        }
    )

    assert [f.member_type for f in find_basic_roles(client, SCOPE)] == [
        "deleted:serviceAccount",
        "deleted:user",
    ]
