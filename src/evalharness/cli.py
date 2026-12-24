"""Command line for the evaluation harness.

  gate              run a policy's cases and decide pass, warn or block (exits 1 on block)
  baseline          run a policy's cases and write the baseline file for review
  dataset check     validate a dataset against its contracts and the application's evidence
  dataset split     split reviewed cases into development and held-out sets, with a manifest

Run from the repository root: relative paths, including uv.lock, are resolved against it.
"""

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path

from evalharness import datasets
from evalharness.adapters import EvidenceSource, get_adapter
from evalharness.contracts import Baseline, Case, GateLevel, GatePolicy
from evalharness.evaluators import evaluators_for
from evalharness.gates import decide, load_baseline, load_policy, save_baseline, summarize
from evalharness.provenance import lock_hash
from evalharness.reports import render_gate_report
from evalharness.runner import RunResult, run_cases, write_artifacts
from evalharness.tasks import task_spec

EXIT_OK = 0
EXIT_FAILED = 1


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    return args.handler(args)


# --- gate and baseline -------------------------------------------------------------------------


def _gate(args: argparse.Namespace) -> int:
    policy, level = _policy_level(args)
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

    target = args.out_dir / f"{policy.application}-{level}"
    write_artifacts(result, target)
    (target / "decision.json").write_text(decision.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
    report = render_gate_report(decision, result)
    (target / "report.md").write_text(report, encoding="utf-8", newline="\n")

    print(report)
    return EXIT_FAILED if decision.outcome == "block" else EXIT_OK


def _baseline(args: argparse.Namespace) -> int:
    policy, level = _policy_level(args)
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
    write_artifacts(result, args.out_dir / f"{policy.application}-{level}-baseline")
    print(f"Baseline written to {path}. Review it, then commit it to approve it.")
    return EXIT_OK


def _policy_level(args: argparse.Namespace) -> tuple[GatePolicy, GateLevel]:
    policy = load_policy(args.policy)
    if args.level not in policy.levels:
        raise SystemExit(f"Policy {args.policy} defines no '{args.level}' level")
    return policy, args.level


def _run(policy: GatePolicy) -> RunResult:
    adapter = get_adapter(policy.application)
    return run_cases(
        adapter=adapter,
        cases=datasets.load_cases(policy.dataset),
        evaluators=evaluators_for(adapter.task_type),
        lock_hash=lock_hash(),
    )


# --- dataset -----------------------------------------------------------------------------------


def _dataset_check(args: argparse.Namespace) -> int:
    cases = datasets.load_cases(args.cases)
    problems = _problems(args.app, cases)
    for problem in problems:
        print(f"- {problem}")
    print(f"{len(cases)} cases checked, {len(problems)} problem(s).")
    return EXIT_FAILED if problems else EXIT_OK


def _dataset_split(args: argparse.Namespace) -> int:
    if args.held_out_out.resolve().is_relative_to(Path.cwd().resolve()):
        raise SystemExit(f"{args.held_out_out} is inside this repository; held-out cases must stay outside it.")

    cases = datasets.load_cases(args.cases)
    problems = _problems(args.app, cases)
    if problems:
        raise SystemExit(f"{len(problems)} dataset problem(s); run 'evalharness dataset check' and fix them first.")

    approved = datasets.approved_cases(cases, datasets.load_review(args.review))
    development, held_out = datasets.stratified_split(approved, args.held_out_fraction, args.seed)
    manifest = datasets.build_manifest(
        dataset_version=approved[0].dataset_version,
        seed=args.seed,
        held_out_fraction=args.held_out_fraction,
        summaries={
            "development": datasets.summarize_split(development, datasets.write_cases(development, args.dev_out)),
            "held_out": datasets.summarize_split(held_out, datasets.write_cases(held_out, args.held_out_out)),
        },
    )
    args.manifest_out.write_text(manifest.model_dump_json(indent=2) + "\n", encoding="utf-8", newline="\n")
    print(
        f"{len(approved)} approved of {len(cases)} cases: {len(development)} development -> {args.dev_out}, "
        f"{len(held_out)} held-out -> {args.held_out_out}. Manifest: {args.manifest_out}"
    )
    return EXIT_OK


def _problems(application: str, cases: tuple[Case, ...]) -> list[str]:
    adapter = get_adapter(application)
    evidence = adapter.evidence_ids() if isinstance(adapter, EvidenceSource) else None
    return datasets.check_cases(cases, task_spec(adapter.task_type), evidence)


# --- argument parsing --------------------------------------------------------------------------


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="evalharness", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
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

    dataset = commands.add_parser("dataset", help="Check and split datasets.").add_subparsers(required=True)

    check = dataset.add_parser("check", help="Validate cases. Exits 1 if any problem is found.")
    check.set_defaults(handler=_dataset_check)
    check.add_argument("--app", required=True, help="Application name, e.g. knowledge_intelligence")
    check.add_argument("--cases", type=Path, required=True, help="Dataset JSON Lines file")

    split = dataset.add_parser("split", help="Split reviewed cases into development and held-out sets.")
    split.set_defaults(handler=_dataset_split)
    split.add_argument("--app", required=True, help="Application name, e.g. knowledge_intelligence")
    split.add_argument("--cases", type=Path, required=True, help="Draft dataset JSON Lines file")
    split.add_argument("--review", type=Path, required=True, help="Review log JSON Lines file")
    split.add_argument("--dev-out", type=Path, required=True, help="Development set output (public)")
    split.add_argument("--held-out-out", type=Path, required=True, help="Held-out set output (outside this repo)")
    split.add_argument("--manifest-out", type=Path, required=True, help="Manifest output (public)")
    split.add_argument("--seed", type=int, required=True, help="Random seed, recorded in the manifest")
    split.add_argument("--held-out-fraction", type=float, default=0.3)
    return parser


if __name__ == "__main__":
    sys.exit(main())
