"""Markdown gate report, shown in the CI job summary and attached to the pull request run."""

from collections import defaultdict

from evalharness.contracts import GateDecision, MetricSummary, Score
from evalharness.runner import RunResult

_ICON = {"pass": "PASS", "warn": "WARN", "block": "BLOCK"}


def render_gate_report(decision: GateDecision, result: RunResult) -> str:
    lines = [
        f"# Gate report: {decision.application} ({decision.level})",
        "",
        f"**Decision: {_ICON[decision.outcome]}**",
        "",
        "| Metric | Observed | Cases | Threshold | Baseline | Max drop | Outcome | Reasons |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for item in decision.results:
        rule = item.rule
        max_drop = "-" if rule.max_drop_from_baseline is None else f"{rule.max_drop_from_baseline:.3f}"
        lines.append(
            f"| {rule.metric} | {_mean(item.observed)} | {_count(item.observed)} | {rule.threshold:.3f} "
            f"| {_mean(item.baseline)} | {max_drop} | {_ICON[item.outcome]} | {'; '.join(item.reasons) or '-'} |"
        )

    lines += ["", "## Failed cases", ""]
    lines += _failed_cases(result.scores) or ["None."]

    runs = result.runs
    lines += [
        "",
        "## Provenance",
        "",
        f"- Dataset version: {result.dataset_version} ({len(result.cases)} cases)",
        f"- Application version: {runs[0].app_version}",
        f"- Model IDs: {', '.join(sorted({run.model_id for run in runs}))}",
        f"- Dependency lock hash: `{runs[0].lock_hash[:12]}`",
        "",
    ]
    return "\n".join(lines)


def _failed_cases(scores: tuple[Score, ...]) -> list[str]:
    by_case: dict[str, list[Score]] = defaultdict(list)
    for score in scores:
        if not score.passed:
            by_case[score.case_id].append(score)
    return [
        f"- **{case_id}**: " + "; ".join(f"{s.metric}: {s.reason}" for s in failed)
        for case_id, failed in sorted(by_case.items())
    ]


def _mean(summary: MetricSummary | None) -> str:
    return "-" if summary is None else f"{summary.mean:.3f}"


def _count(summary: MetricSummary | None) -> str:
    return "-" if summary is None else str(summary.n_cases)
