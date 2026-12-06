from collections.abc import Mapping
from typing import Any

from gcp_iam_lp.models import RecommendationSummary

RECOMMENDER = "google.iam.policy.Recommender"
_BINDING_PATH = "/iamPolicy/bindings/*"
_MEMBER_PATH = f"{_BINDING_PATH}/members/*"


def parent(project: str) -> str:
    return f"projects/{project}/locations/global/recommenders/{RECOMMENDER}"


def _enum_text(value: Any) -> str:
    name = getattr(value, "name", None)
    if name:
        return str(name)
    return str(value)


def _filter_text(value: object) -> str:
    if isinstance(value, str):
        return value
    text = getattr(value, "string_value", None)
    if isinstance(text, str):
        return text
    return ""


def _removal(operation: Any) -> str:
    path = getattr(operation, "path", "")
    resource = getattr(operation, "resource", "")
    target = f" on {resource}" if resource else ""
    filters = getattr(operation, "path_filters", None) or {}
    role = _filter_text(filters.get(f"{_BINDING_PATH}/role"))
    member = _filter_text(filters.get(_MEMBER_PATH)) or _filter_text(
        getattr(operation, "value", None)
    )
    if not member:
        matcher = getattr(operation, "value_matcher", None)
        pattern = getattr(matcher, "matches_pattern", "")
        if pattern:
            member = f"member matching {pattern}"
    if path != _MEMBER_PATH or not role or not member:
        location = f" at {path}" if path else ""
        return f"unparsed removal{location}{target}"

    condition = _filter_text(filters.get(f"{_BINDING_PATH}/condition/expression"))
    if condition:
        return f"{member} {role}{target} if {condition}"
    return f"{member} {role}{target}"


def _addition(operation: Any) -> str:
    resource = getattr(operation, "resource", "")
    target = f" on {resource}" if resource else ""
    value = getattr(operation, "value", None)
    if isinstance(value, Mapping):
        role = value.get("role")
        members = value.get("members")
        if isinstance(role, str) and members:
            joined = ", ".join(str(m) for m in members)
            return f"{joined} {role}{target}"
    path = getattr(operation, "path", "")
    location = f" at {path}" if path else ""
    return f"unparsed addition{location}{target}"


def list_summaries(client: Any, project: str) -> list[RecommendationSummary]:
    summaries: list[RecommendationSummary] = []
    recs = client.list_recommendations(request={"parent": parent(project)})
    for rec in recs:
        removals: list[str] = []
        additions: list[str] = []
        content = getattr(rec, "content", None)
        for group in getattr(content, "operation_groups", ()):
            for operation in getattr(group, "operations", ()):
                action = getattr(operation, "action", "")
                if action == "remove":
                    removals.append(_removal(operation))
                elif action == "add":
                    additions.append(_addition(operation))
        summaries.append(
            RecommendationSummary(
                name=rec.name,
                etag=rec.etag,
                state=_enum_text(rec.state_info.state),
                primary_impact=_enum_text(rec.primary_impact.category),
                subtype=str(getattr(rec, "recommender_subtype", "")),
                removals=tuple(removals) or ("unparsed recommendation",),
                additions=tuple(additions),
            )
        )
    return summaries


def mark_claimed(client: Any, name: str, etag: str) -> None:
    client.mark_recommendation_claimed(request={"name": name, "etag": etag})
