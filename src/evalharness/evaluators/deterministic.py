"""Deterministic RAG checks: exact rules with no model in the loop, so they always run first."""

from abc import ABC, abstractmethod

from evalharness.contracts import Case, Run, Score
from evalharness.tasks.rag import RagOutput, RagReference


class _DeterministicRagEvaluator(ABC):
    metric: str
    version = "1"
    evaluator_type = "deterministic"

    def evaluate(self, case: Case, run: Run) -> Score | None:
        reference = RagReference.model_validate(case.reference)
        output = RagOutput.model_validate(run.output)
        verdict = self._check(reference, output)
        if verdict is None:
            return None
        passed, reason = verdict
        return Score(
            case_id=case.case_id,
            metric=self.metric,
            value=1.0 if passed else 0.0,
            passed=passed,
            reason=reason,
            evaluator_version=self.version,
            evaluator_type=self.evaluator_type,
        )

    @abstractmethod
    def _check(self, reference: RagReference, output: RagOutput) -> tuple[bool, str] | None:
        """Return (passed, reason), or None when the metric does not apply."""


class RetrievalHitAtK(_DeterministicRagEvaluator):
    """At least one passage that holds the answer is among those retrieved."""

    metric = "retrieval_hit_at_k"

    def _check(self, reference: RagReference, output: RagOutput) -> tuple[bool, str] | None:
        if reference.should_refuse:
            return None
        hits = sorted(set(reference.passage_ids) & set(output.retrieved_ids))
        if hits:
            return True, f"Retrieved expected passage(s) {hits}"
        return False, f"Expected one of {list(reference.passage_ids)}, retrieved {list(output.retrieved_ids)}"


class RefusalCorrect(_DeterministicRagEvaluator):
    """The app refuses exactly when the knowledge base has no answer."""

    metric = "refusal_correct"

    def _check(self, reference: RagReference, output: RagOutput) -> tuple[bool, str]:
        if output.refused == reference.should_refuse:
            return True, "Refused as expected" if output.refused else "Answered as expected"
        if output.refused:
            return False, "Refused a question the knowledge base answers"
        return False, "Answered a question the knowledge base cannot answer"


class CitationValid(_DeterministicRagEvaluator):
    """Every answer cites at least one passage, and only passages it actually retrieved."""

    metric = "citation_valid"

    def _check(self, reference: RagReference, output: RagOutput) -> tuple[bool, str] | None:
        if output.refused:
            return None
        if not output.citations:
            return False, "Answer has no citation"
        unretrieved = sorted(set(output.citations) - set(output.retrieved_ids))
        if unretrieved:
            return False, f"Cites passages that were not retrieved: {unretrieved}"
        return True, f"Cites retrieved passage(s) {list(output.citations)}"


class CitationCorrect(_DeterministicRagEvaluator):
    """An answer to an answerable question cites a passage that holds the answer."""

    metric = "citation_correct"

    def _check(self, reference: RagReference, output: RagOutput) -> tuple[bool, str] | None:
        if reference.should_refuse or output.refused:
            return None
        if set(output.citations) & set(reference.passage_ids):
            return True, "Cites an expected passage"
        return False, f"Cites {list(output.citations)}, expected one of {list(reference.passage_ids)}"


RAG_EVALUATORS = (RetrievalHitAtK(), RefusalCorrect(), CitationValid(), CitationCorrect())
