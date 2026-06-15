"""End-to-end query function used by the UI and evaluation scripts."""

from __future__ import annotations

from typing import Any

from generator import format_sources, generate_response
from retriever import ReviewRetriever

_retriever: ReviewRetriever | None = None


def get_retriever() -> ReviewRetriever:
    global _retriever
    if _retriever is None:
        _retriever = ReviewRetriever()
        if _retriever.collection.count() == 0:
            _retriever.embed_and_store()
    return _retriever


def ask(question: str, top_k: int | None = None) -> dict[str, Any]:
    retriever = get_retriever()
    chunks = retriever.retrieve(question, top_k=top_k)
    answer = generate_response(question, chunks)
    sources = format_sources(chunks)
    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "chunks": chunks,
    }
