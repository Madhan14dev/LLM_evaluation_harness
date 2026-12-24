"""Stand-in Knowledge Intelligence application: a small, deterministic RAG app.

It exists so the harness has a real application to test before the actual
Knowledge Intelligence app is connected (see docs/decisions/0001).
"""

from ki_app.pipeline import AppResponse, KnowledgeApp, TraceEvent

__version__ = "0.1.0"

__all__ = ["AppResponse", "KnowledgeApp", "TraceEvent", "__version__"]
