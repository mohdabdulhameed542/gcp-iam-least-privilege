import pytest
from conftest import ETAG, PARENT, PROJECT, RECOMMENDATION, FakeRecommender, load_recommendation

from gcp_iam_lp.models import RecommendationSummary
from gcp_iam_lp.recommendations import list_summaries, mark_claimed, parent
from gcp_iam_lp.report import to_markdown


def test_parent_uses_project_global_location_and_recommender() -> None:
    assert parent(PROJECT) == PARENT


@pytest.mark.parametrize(
    ("fixture", "recommendation_id", "removal"),
    [
        ("remove.json", "one", "user:a@example.com roles/owner"),
        ("replace.json", "two", "group:team@example.com roles/editor"),
        (
            "conditional.json",
            "three",
            r"member matching user:reviewer@example\.com roles/storage.objectViewer",
        ),
        ("unrecognised.json", "four", "unparsed removal at /iamPolicy/auditConfigs/*"),
    ],
)
def test_list_summaries_parses_removals(fixture: str, recommendation_id: str, removal: str) -> None:
    recommendation = load_recommendation(fixture)
    subtype = recommendation.recommender_subtype
    client = FakeRecommender([recommendation])
    target = f"//cloudresourcemanager.googleapis.com/projects/{PROJECT}"
    condition = " if request.time < timestamp('2030-01-01T00:00:00Z')"
    expected = f"{removal} on {target}"
    additions: tuple[str, ...] = ()
    if fixture == "replace.json":
        additions = (f"group:team@example.com roles/compute.viewer on {target}",)
    if fixture == "conditional.json":
        expected += condition

    assert list_summaries(client, PROJECT) == [
        RecommendationSummary(
            name=f"{PARENT}/recommendations/{recommendation_id}",
            etag=ETAG,
            state="ACTIVE",
            primary_impact="SECURITY",
            subtype=subtype,
            removals=(expected,),
            additions=additions,
        ),
    ]
    assert client.list_requests == [{"parent": PARENT}]
    assert client.mark_requests == []


def test_replace_role_reports_subtype_and_added_role() -> None:
    client = FakeRecommender([load_recommendation("replace.json")])
    target = f"//cloudresourcemanager.googleapis.com/projects/{PROJECT}"

    [summary] = list_summaries(client, PROJECT)

    assert summary.subtype == "REPLACE_ROLE"
    assert summary.removals == (f"group:team@example.com roles/editor on {target}",)
    assert summary.additions == (f"group:team@example.com roles/compute.viewer on {target}",)
    assert "roles/compute.viewer" in to_markdown([summary])


def test_mark_claimed_sends_name_and_etag(fake_recommender: FakeRecommender) -> None:
    mark_claimed(fake_recommender, RECOMMENDATION, ETAG)

    assert fake_recommender.mark_requests == [{"name": RECOMMENDATION, "etag": ETAG}]
    assert fake_recommender.list_requests == []
