from conftest import RESOURCE_A, RESOURCE_B, SCOPE, FakeAsset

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
        {"scope": SCOPE, "query": "policy:roles/owner"},
        {"scope": SCOPE, "query": "policy:roles/editor"},
        {"scope": SCOPE, "query": "policy:roles/viewer"},
    ]
