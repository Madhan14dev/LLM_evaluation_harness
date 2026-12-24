"""Turns scores into a pass, warn or block decision."""

from collections import defaultdict

from evalharness.contracts import (
    Baseline,
    GateDecision,
    GateLevel,
    GateRule,
    LevelPolicy,
    MetricSummary,
    Outcome,
    RuleResult,
    Score,
)

_SEVERITY: dict[Outcome, int] = {"pass": 0, "warn": 1, "block": 2}
# Guards the baseline comparison against float noise in means such as 15/16.
_TOLERANCE = 1e-9


def summarize(scores: tuple[Score, ...]) -> dict[str, MetricSummary]:
    values: dict[str, list[float]] = defaultdict(list)
    for score in scores:
        values[score.metric].append(score.value)
    return {
        metric: MetricSummary(mean=sum(metric_values) / len(metric_values), n_cases=len(metric_values))
        for metric, metric_values in values.items()
    }


def decide(
    application: str,
    level: GateLevel,
    policy: LevelPolicy,
    observed: dict[str, MetricSummary],
    dataset_version: str,
    baseline: Baseline | None,
) -> GateDecision:
    comparable = baseline if baseline is not None and baseline.dataset_version == dataset_version else None
    baseline_note = _baseline_note(baseline, dataset_version)
    results = tuple(
        _apply_rule(rule, observed.get(rule.metric), comparable, baseline_note) for rule in policy.rules
    )
    outcome = max((result.outcome for result in results), key=_SEVERITY.__getitem__)
    return GateDecision(application=application, level=level, outcome=outcome, results=results)


def _apply_rule(
    rule: GateRule,
    observed: MetricSummary | None,
    baseline: Baseline | None,
    baseline_note: str,
) -> RuleResult:
    reference = baseline.metrics.get(rule.metric) if baseline is not None else None
    failures: list[str] = []
    notes: list[str] = []

    if observed is None or observed.n_cases < rule.min_cases:
        count = 0 if observed is None else observed.n_cases
        failures.append(f"Only {count} scored cases; the rule needs at least {rule.min_cases}")
    else:
        if observed.mean < rule.threshold:
            failures.append(f"Mean {observed.mean:.3f} is below the threshold {rule.threshold:.3f}")
        if rule.max_drop_from_baseline is not None:
            if reference is None:
                notes.append(baseline_note or f"Baseline has no value for {rule.metric}; comparison skipped")
            elif observed.mean < reference.mean - rule.max_drop_from_baseline - _TOLERANCE:
                failures.append(
                    f"Mean {observed.mean:.3f} fell more than {rule.max_drop_from_baseline:.3f} "
                    f"below the baseline {reference.mean:.3f}"
                )

    if failures:
        outcome: Outcome = rule.action
    elif notes:
        outcome = "warn"  # A missing comparison is never reported as a clean pass.
    else:
        outcome = "pass"
    return RuleResult(
        rule=rule,
        observed=observed,
        baseline=reference,
        outcome=outcome,
        reasons=tuple(failures + notes),
    )


def _baseline_note(baseline: Baseline | None, dataset_version: str) -> str:
    if baseline is None:
        return "No baseline recorded yet; comparison skipped"
    if baseline.dataset_version != dataset_version:
        return (
            f"Baseline is for dataset {baseline.dataset_version}, this run used {dataset_version}; "
            "comparison skipped"
        )
    return ""
