from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest
from google.cloud import recommender_v1

PROJECT = "my-project"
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
    def __init__(self, results: list[recommender_v1.Recommendation]) -> None:
        self.results = results
        self.list_requests: list[Request] = []
        self.mark_requests: list[Request] = []

    def list_recommendations(self, *, request: Request) -> list[recommender_v1.Recommendation]:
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
            "roles:roles/owner": [
                policy(RESOURCE_B, binding("roles/owner", "user:a@example.com")),
                policy(
                    RESOURCE_A,
                    binding("roles/owner", "user:z@example.com", "allUsers"),
                    binding("roles/editor", "user:ignored@example.com"),
                ),
            ],
            "roles:roles/editor": [
                policy(RESOURCE_A, binding("roles/editor", "group:team@example.com")),
            ],
            "roles:roles/viewer": [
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


def load_recommendation(filename: str) -> recommender_v1.Recommendation:
    path = Path(__file__).parent / "fixtures" / "recommendations" / filename
    recommendation: recommender_v1.Recommendation = recommender_v1.Recommendation.from_json(
        path.read_text(encoding="utf-8")
    )
    return recommendation


@pytest.fixture
def fake_recommender() -> FakeRecommender:
    return FakeRecommender([load_recommendation("remove.json")])
