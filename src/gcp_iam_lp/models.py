from dataclasses import dataclass


@dataclass(frozen=True)
class BasicRoleFinding:
    resource: str
    role: str
    member: str
    member_type: str


@dataclass(frozen=True)
class KeyFinding:
    service_account: str
    key_name: str
    age_days: int
    expires: bool
    disabled: bool


@dataclass(frozen=True)
class RecommendationSummary:
    name: str
    etag: str
    state: str
    primary_impact: str
    subtype: str
    removals: tuple[str, ...]
    additions: tuple[str, ...]
