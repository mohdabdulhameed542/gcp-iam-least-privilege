from conftest import ETAG, PARENT, PROJECT, RECOMMENDATION, FakeRecommender

from gcp_iam_lp.models import RecommendationSummary
from gcp_iam_lp.recommendations import list_summaries, mark_claimed, parent


def test_parent_uses_project_global_location_and_recommender() -> None:
    assert parent(PROJECT) == PARENT


def test_list_summaries_includes_only_remove_operations(fake_recommender: FakeRecommender) -> None:
    assert list_summaries(fake_recommender, PROJECT) == [
        RecommendationSummary(
            name=RECOMMENDATION,
            etag=ETAG,
            state="ACTIVE",
            primary_impact="SECURITY",
            removals=("user:a@example.com roles/owner", "group:team@example.com roles/editor"),
        ),
    ]
    assert fake_recommender.list_requests == [{"parent": PARENT}]
    assert fake_recommender.mark_requests == []


def test_mark_claimed_sends_name_and_etag(fake_recommender: FakeRecommender) -> None:
    mark_claimed(fake_recommender, RECOMMENDATION, ETAG)

    assert fake_recommender.mark_requests == [{"name": RECOMMENDATION, "etag": ETAG}]
    assert fake_recommender.list_requests == []
