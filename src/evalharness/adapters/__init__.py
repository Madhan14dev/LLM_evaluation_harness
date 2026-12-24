"""Registry of application adapters, keyed by the application name used in policies."""

from collections.abc import Callable

from evalharness.adapters.base import Adapter, Invocation
from evalharness.adapters.knowledge_intelligence import KnowledgeIntelligenceAdapter

_FACTORIES: dict[str, Callable[[], Adapter]] = {
    KnowledgeIntelligenceAdapter.application: KnowledgeIntelligenceAdapter,
}


def get_adapter(application: str) -> Adapter:
    try:
        return _FACTORIES[application]()
    except KeyError:
        known = ", ".join(sorted(_FACTORIES))
        raise KeyError(f"No adapter for application '{application}'. Known: {known}") from None


__all__ = ["Adapter", "Invocation", "get_adapter"]
