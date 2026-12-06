from typing import Any

from gcp_iam_lp.models import RecommendationSummary

RECOMMENDER = "google.iam.policy.Recommender"


def parent(project: str) -> str:
    return f"projects/{project}/locations/global/recommenders/{RECOMMENDER}"


def _enum_text(value: Any) -> str:
    name = getattr(value, "name", None)
    if name:
        return str(name)
    return str(value)


def _filter_text(value: Any) -> str:
    text = getattr(value, "string_value", None)
    if isinstance(text, str):
        return text
    return str(value)


def _removal(operation: Any) -> str:
    filters = getattr(operation, "path_filters", None)
    if filters:
        member: str | None = None
        role: str | None = None
        for key, value in filters.items():
            key_text = str(key)
            if key_text.endswith("/role"):
                role = _filter_text(value)
            elif key_text.endswith("/members/*"):
                member = _filter_text(value)
        if member and role:
            return f"{member} {role}"
    return str(operation.path)


def list_summaries(client: Any, project: str) -> list[RecommendationSummary]:
    summaries: list[RecommendationSummary] = []
    recs = client.list_recommendations(request={"parent": parent(project)})
    for rec in recs:
        removals: list[str] = []
        for group in rec.content.operation_groups:
            for operation in group.operations:
                if operation.action == "remove":
                    removals.append(_removal(operation))
        summaries.append(
            RecommendationSummary(
                name=rec.name,
                etag=rec.etag,
                state=_enum_text(rec.state_info.state),
                primary_impact=_enum_text(rec.primary_impact.category),
                removals=tuple(removals),
            )
        )
    return summaries


def mark_claimed(client: Any, name: str, etag: str) -> None:
    client.mark_recommendation_claimed(request={"name": name, "etag": etag})
