from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest

PROJECT = "example-project"
SCOPE = f"projects/{PROJECT}"
RESOURCE_A = f"{SCOPE}/resources/a"
RESOURCE_B = f"{SCOPE}/resources/b"
ACCOUNT_A = f"{SCOPE}/serviceAccounts/audit@example.com"
ACCOUNT_B = f"{SCOPE}/serviceAccounts/report@example.com"
KEY_A = f"{ACCOUNT_A}/keys/a"
KEY_B = f"{ACCOUNT_B}/keys/b"
PARENT = f"{SCOPE}/locations/global/recommenders/google.iam.policy.Recommender"
RECOMMENDATION = f"{PARENT}/recommendations/one"
ETAG = "etag-one"
NOW = datetime(2026, 12, 6, 12, tzinfo=UTC)

type Request = dict[str, object]


class FakeAsset:
    def __init__(self, results: dict[str, list[SimpleNamespace]]) -> None:
        self.results = results
        self.requests: list[Request] = []

    def search_all_iam_policies(self, *, request: Request) -> list[SimpleNamespace]:
        self.requests.append(request)
        return self.results[str(request["query"])]


class FakeIam:
    def __init__(
        self,
        accounts: list[SimpleNamespace],
        keys: dict[str, list[SimpleNamespace]],
    ) -> None:
        self.accounts = accounts
        self.keys = keys
        self.account_requests: list[Request] = []
        self.key_requests: list[Request] = []

    def list_service_accounts(self, *, request: Request) -> list[SimpleNamespace]:
        self.account_requests.append(request)
        return self.accounts

    def list_service_account_keys(self, *, request: Request) -> SimpleNamespace:
        self.key_requests.append(request)
        return SimpleNamespace(keys=self.keys[str(request["name"])])


class FakeRecommender:
    def __init__(self, results: list[SimpleNamespace]) -> None:
        self.results = results
        self.list_requests: list[Request] = []
        self.mark_requests: list[Request] = []

    def list_recommendations(self, *, request: Request) -> list[SimpleNamespace]:
        self.list_requests.append(request)
        return self.results

    def mark_recommendation_claimed(self, *, request: Request) -> None:
        self.mark_requests.append(request)


def binding(role: str, *members: str) -> SimpleNamespace:
    return SimpleNamespace(role=role, members=members)


def policy(resource: str, *bindings: SimpleNamespace) -> SimpleNamespace:
    return SimpleNamespace(
        resource=resource,
        policy=SimpleNamespace(bindings=bindings),
    )


@pytest.fixture
def fake_asset() -> FakeAsset:
    return FakeAsset(
        {
            "policy:roles/owner": [
                policy(RESOURCE_B, binding("roles/owner", "user:a@example.com")),
                policy(
                    RESOURCE_A,
                    binding("roles/owner", "user:z@example.com", "allUsers"),
                    binding("roles/editor", "user:ignored@example.com"),
                ),
            ],
            "policy:roles/editor": [
                policy(RESOURCE_A, binding("roles/editor", "group:team@example.com")),
            ],
            "policy:roles/viewer": [
                policy(
                    RESOURCE_A,
                    binding("roles/viewer", "serviceAccount:audit@example.com"),
                ),
            ],
        },
    )


@pytest.fixture
def fake_iam() -> FakeIam:
    return FakeIam(
        [
            SimpleNamespace(name=ACCOUNT_A, email="audit@example.com"),
            SimpleNamespace(name=ACCOUNT_B, email="report@example.com"),
        ],
        {
            ACCOUNT_A: [
                SimpleNamespace(
                    name=KEY_A,
                    valid_after_time=NOW - timedelta(days=2, hours=23),
                    valid_before_time=datetime(9999, 12, 31, tzinfo=UTC),
                    disabled=False,
                ),
            ],
            ACCOUNT_B: [
                SimpleNamespace(
                    name=KEY_B,
                    valid_after_time=NOW - timedelta(hours=23),
                    valid_before_time=NOW + timedelta(days=7),
                    disabled=True,
                ),
            ],
        },
    )


def operation(action: str, member: str, role: str) -> SimpleNamespace:
    member_path = "/iamPolicy/bindings/*/members/*"
    return SimpleNamespace(
        action=action,
        path=member_path,
        value=member,
        path_filters={
            "member": member,
            "role": role,
            member_path: member,
            "/iamPolicy/bindings/*/role": role,
        },
    )


@pytest.fixture
def fake_recommender() -> FakeRecommender:
    return FakeRecommender(
        [
            SimpleNamespace(
                name=RECOMMENDATION,
                etag=ETAG,
                state_info=SimpleNamespace(state=SimpleNamespace(name="ACTIVE")),
                primary_impact=SimpleNamespace(
                    category=SimpleNamespace(name="SECURITY"),
                ),
                content=SimpleNamespace(
                    operation_groups=[
                        SimpleNamespace(
                            operations=[
                                operation("remove", "user:a@example.com", "roles/owner"),
                                operation("add", "user:b@example.com", "roles/viewer"),
                            ],
                        ),
                        SimpleNamespace(
                            operations=[
                                operation("remove", "group:team@example.com", "roles/editor"),
                            ],
                        ),
                    ],
                ),
            ),
        ],
    )
