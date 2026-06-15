"""Grounded answer generation with Groq."""

from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv
from groq import Groq

from config import GROQ_MODEL, MAX_DISTANCE

load_dotenv()

SYSTEM_PROMPT = """You are The Unofficial Guide, a student knowledge assistant for NJIT math professors.

Rules:
1. Answer ONLY using the provided document excerpts.
2. Do NOT use outside knowledge, assumptions, or guesses.
3. If the excerpts do not contain enough information, reply exactly:
   "I don't have enough information on that."
4. Keep answers concise and specific.
5. Mention professor names and courses when they appear in the excerpts.
6. Do not invent ratings, policies, or student opinions that are not in the excerpts.
"""


def format_context(chunks: list[dict[str, Any]]) -> str:
    blocks = []
    for index, chunk in enumerate(chunks, start=1):
        blocks.append(
            f"[Excerpt {index} | Source: {chunk['source']} | Professor: {chunk['professor']}]\n"
            f"{chunk['text']}"
        )
    return "\n\n".join(blocks)


def generate_response(question: str, chunks: list[dict[str, Any]]) -> str:
    """Generate a grounded answer from retrieved chunks."""
    if not chunks:
        return "I don't have enough information on that."

    usable_chunks = [chunk for chunk in chunks if chunk["distance"] <= MAX_DISTANCE]
    if not usable_chunks:
        return "I don't have enough information on that."

    context = format_context(usable_chunks)
    user_prompt = (
        f"Question: {question}\n\n"
        f"Document excerpts:\n{context}\n\n"
        "Write a grounded answer using only the excerpts above."
    )

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key or api_key == "your_key_here":
        return _fallback_answer(question, usable_chunks)

    client = Groq(api_key=api_key)
    completion = client.chat.completions.create(
        model=GROQ_MODEL,
        temperature=0.1,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )
    return completion.choices[0].message.content.strip()


def _fallback_answer(question: str, chunks: list[dict[str, Any]]) -> str:
    """Deterministic fallback when no Groq API key is configured."""
    primary = chunks[:3]
    joined = " ".join(chunk["text"] for chunk in primary)
    if len(joined.split()) < 8:
        return "I don't have enough information on that."

    professors = sorted({chunk["professor"] for chunk in primary})
    snippet = joined[:650].rsplit(" ", 1)[0] + "..."
    return (
        f"Based on retrieved student reviews for {', '.join(professors)}, "
        f"students mention: {snippet} "
        f"(Set GROQ_API_KEY in .env for full LLM-generated answers.)"
    )


def format_sources(chunks: list[dict[str, Any]]) -> list[str]:
    seen = set()
    sources = []
    for chunk in chunks:
        label = f"{chunk['source']} (chunk {chunk['chunk_index']}, professor: {chunk['professor']})"
        if label not in seen:
            seen.add(label)
            sources.append(label)
    return sources
