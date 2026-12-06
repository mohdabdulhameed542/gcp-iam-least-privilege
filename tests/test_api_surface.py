"""Check that the client methods and message fields used here exist in the pinned libraries."""

from typing import Any

import pytest
from google.cloud import asset_v1, iam_admin_v1, recommender_v1


def _fields(message: Any) -> set[str]:
    return set(message.meta.fields)


@pytest.mark.parametrize(
    ("client", "method"),
    [
        (asset_v1.AssetServiceClient, "search_all_iam_policies"),
        (iam_admin_v1.IAMClient, "list_service_accounts"),
        (iam_admin_v1.IAMClient, "list_service_account_keys"),
        (recommender_v1.RecommenderClient, "list_recommendations"),
        (recommender_v1.RecommenderClient, "mark_recommendation_claimed"),
    ],
)
def test_client_methods_exist(client: Any, method: str) -> None:
    assert hasattr(client, method)


@pytest.mark.parametrize(
    ("message", "names"),
    [
        (asset_v1.SearchAllIamPoliciesRequest, {"scope", "query"}),
        (asset_v1.IamPolicySearchResult, {"resource", "policy"}),
        (iam_admin_v1.ListServiceAccountsRequest, {"name"}),
        (iam_admin_v1.ListServiceAccountKeysRequest, {"name", "key_types"}),
        (iam_admin_v1.ListServiceAccountKeysResponse, {"keys"}),
        (iam_admin_v1.ServiceAccount, {"name", "email"}),
        (
            iam_admin_v1.ServiceAccountKey,
            {"name", "valid_after_time", "valid_before_time", "disabled"},
        ),
        (recommender_v1.ListRecommendationsRequest, {"parent"}),
        (recommender_v1.MarkRecommendationClaimedRequest, {"name", "etag"}),
        (
            recommender_v1.Recommendation,
            {"name", "etag", "state_info", "primary_impact", "content"},
        ),
        (recommender_v1.RecommendationContent, {"operation_groups"}),
        (recommender_v1.OperationGroup, {"operations"}),
        (
            recommender_v1.Operation,
            {"action", "resource", "path", "path_filters", "value", "value_matcher"},
        ),
        (recommender_v1.ValueMatcher, {"matches_pattern"}),
        (recommender_v1.Impact, {"category"}),
        (recommender_v1.RecommendationStateInfo, {"state"}),
    ],
)
def test_message_fields_exist(message: Any, names: set[str]) -> None:
    assert names <= _fields(message)


def test_user_managed_key_type_exists() -> None:
    assert hasattr(iam_admin_v1.ListServiceAccountKeysRequest.KeyType, "USER_MANAGED")
