"""Loads cases, runs them through an adapter, and scores every run."""

import json
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from evalharness.adapters import Adapter
from evalharness.contracts import Case, Run, Score
from evalharness.evaluators import Evaluator


@dataclass(frozen=True)
class RunResult:
    cases: tuple[Case, ...]
    runs: tuple[Run, ...]
    scores: tuple[Score, ...]

    @property
    def dataset_version(self) -> str:
        return self.cases[0].dataset_version


def load_cases(path: Path) -> tuple[Case, ...]:
    """Read a JSON Lines dataset. One dataset file must hold one dataset version and unique IDs."""
    with path.open(encoding="utf-8") as handle:
        cases = tuple(Case.model_validate_json(line) for line in handle if line.strip())

    if not cases:
        raise ValueError(f"{path} contains no cases")
    ids = [case.case_id for case in cases]
    duplicates = sorted({case_id for case_id in ids if ids.count(case_id) > 1})
    if duplicates:
        raise ValueError(f"{path} has duplicate case IDs: {duplicates}")
    versions = {case.dataset_version for case in cases}
    if len(versions) > 1:
        raise ValueError(f"{path} mixes dataset versions: {sorted(versions)}")
    return cases


def run_cases(
    adapter: Adapter,
    cases: tuple[Case, ...],
    evaluators: tuple[Evaluator, ...],
    lock_hash: str,
) -> RunResult:
    runs: list[Run] = []
    scores: list[Score] = []
    for case in cases:
        run = _run_one(adapter, case, lock_hash)
        runs.append(run)
        scores.extend(score for evaluator in evaluators if (score := evaluator.evaluate(case, run)) is not None)
    return RunResult(cases=cases, runs=tuple(runs), scores=tuple(scores))


def _run_one(adapter: Adapter, case: Case, lock_hash: str) -> Run:
    started_at = datetime.now(UTC)
    started = time.perf_counter()
    invocation = adapter.invoke(case)
    latency_ms = (time.perf_counter() - started) * 1000
    return Run(
        case_id=case.case_id,
        application=adapter.application,
        app_version=adapter.app_version,
        dataset_version=case.dataset_version,
        latency_ms=round(latency_ms, 3),
        lock_hash=lock_hash,
        started_at=started_at,
        **invocation.model_dump(),
    )


def write_artifacts(result: RunResult, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    _write_jsonl(out_dir / "runs.jsonl", [run.model_dump(mode="json") for run in result.runs])
    _write_jsonl(out_dir / "scores.jsonl", [score.model_dump(mode="json") for score in result.scores])


def _write_jsonl(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for record in records:
            handle.write(json.dumps(record, sort_keys=True) + "\n")
