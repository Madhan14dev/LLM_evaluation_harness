"""Gate: the rules that turn scores into pass, warn or block, and the baseline they compare with."""

from datetime import datetime
from pathlib import Path
from typing import Literal

from pydantic import Field

from evalharness.contracts._base import Contract

GateLevel = Literal["quick", "full", "release"]
RuleAction = Literal["warn", "block"]
Outcome = Literal["pass", "warn", "block"]


class GateRule(Contract):
    metric: str
    threshold: float = Field(ge=0, le=1)
    """Lowest acceptable mean score for the metric."""
    max_drop_from_baseline: float | None = Field(default=None, ge=0)
    """Largest allowed fall below the baseline mean; None skips the comparison."""
    min_cases: int = Field(ge=1)
    """Fewer scored cases than this is too little evidence, and triggers the action."""
    action: RuleAction
    """What happens when the rule fails."""


class LevelPolicy(Contract):
    baseline: Path
    rules: tuple[GateRule, ...] = Field(min_length=1)


class GatePolicy(Contract):
    application: str
    dataset: Path
    levels: dict[GateLevel, LevelPolicy]


class MetricSummary(Contract):
    mean: float
    n_cases: int = Field(ge=0)


class Baseline(Contract):
    application: str
    level: GateLevel
    dataset_version: str
    app_version: str
    model_ids: tuple[str, ...]
    lock_hash: str
    created_at: datetime
    metrics: dict[str, MetricSummary]


class RuleResult(Contract):
    rule: GateRule
    observed: MetricSummary | None
    baseline: MetricSummary | None
    outcome: Outcome
    reasons: tuple[str, ...]


class GateDecision(Contract):
    application: str
    level: GateLevel
    outcome: Outcome
    results: tuple[RuleResult, ...]
