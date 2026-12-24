"""Command line: `evalharness gate` decides on a change; `evalharness baseline` records the reference.

Run from the repository root: policy, dataset, baseline and uv.lock paths are relative to it.
"""

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path

from evalharness.adapters import get_adapter
from evalharness.contracts import Baseline, GateLevel, GatePolicy
from evalharness.evaluators import evaluators_for
from evalharness.gates import decide, load_baseline, load_policy, save_baseline, summarize
from evalharness.provenance import lock_hash
from evalharness.reports import render_gate_report
from evalharness.runner import RunResult, load_cases, run_cases, write_artifacts

EXIT_OK = 0
EXIT_BLOCKED = 1


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    policy = load_policy(args.policy)
    if args.level not in policy.levels:
        raise SystemExit(f"Policy {args.policy} defines no '{args.level}' level")
    return args.handler(policy, args.level, args.out_dir)


def _gate(policy: GatePolicy, level: GateLevel, out_dir: Path) -> int:
    level_policy = policy.levels[level]
    result = _run(policy)
    decision = decide(
        application=policy.application,
        level=level,
        policy=level_policy,
        observed=summarize(result.scores),
        dataset_version=result.dataset_version,
        baseline=load_baseline(level_policy.baseline),
    )

    target = out_dir / f"{policy.application}-{level}"
    write_artifacts(result, target)
    (target / "decision.json").write_text(decision.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
    report = render_gate_report(decision, result)
    (target / "report.md").write_text(report, encoding="utf-8", newline="\n")

    print(report)
    return EXIT_BLOCKED if decision.outcome == "block" else EXIT_OK


def _baseline(policy: GatePolicy, level: GateLevel, out_dir: Path) -> int:
    result = _run(policy)
    path = policy.levels[level].baseline
    baseline = Baseline(
        application=policy.application,
        level=level,
        dataset_version=result.dataset_version,
        app_version=result.runs[0].app_version,
        model_ids=tuple(sorted({run.model_id for run in result.runs})),
        lock_hash=result.runs[0].lock_hash,
        created_at=datetime.now(UTC),
        metrics=summarize(result.scores),
    )
    save_baseline(baseline, path)
    write_artifacts(result, out_dir / f"{policy.application}-{level}-baseline")
    print(f"Baseline written to {path}. Review it, then commit it to approve it.")
    return EXIT_OK


def _run(policy: GatePolicy) -> RunResult:
    adapter = get_adapter(policy.application)
    return run_cases(
        adapter=adapter,
        cases=load_cases(policy.dataset),
        evaluators=evaluators_for(adapter.task_type),
        lock_hash=lock_hash(),
    )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="evalharness", description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(required=True)
    for name, handler, help_text in (
        ("gate", _gate, "Run the cases and decide pass, warn or block. Exits 1 on block."),
        ("baseline", _baseline, "Run the cases and write the baseline file for review."),
    ):
        command = commands.add_parser(name, help=help_text)
        command.set_defaults(handler=handler)
        command.add_argument("--policy", type=Path, required=True, help="Gate policy YAML file")
        command.add_argument("--level", choices=("quick", "full", "release"), default="quick")
        command.add_argument("--out-dir", type=Path, default=Path("artifacts"), help="Where run artefacts go")
    return parser


if __name__ == "__main__":
    sys.exit(main())
