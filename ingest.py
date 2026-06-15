"""Document ingestion: load, clean, and chunk Rate My Professor review exports."""

from __future__ import annotations

import json
import re
from pathlib import Path

from config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    CHUNKS_PATH,
    CLEANED_DIR,
    DOCUMENTS_DIR,
    RAW_DIR,
)

BOILERPLATE_LINES = {
    "rate",
    "arrow icon",
    "compare",
    "helpful",
    "thumbs up",
    "thumbs down",
    "all courses",
    "load more ratings",
    "similar professors",
    "rating distribution",
    "student ratings",
    "reviewed:",
}

BOILERPLATE_PATTERNS = [
    re.compile(r"^i'?m professor ", re.I),
    re.compile(r"^\d+\.\d+$"),
    re.compile(r"^/ 5$"),
    re.compile(r"^overall quality based on \d+ ratings$", re.I),
    re.compile(r"^professor in the ", re.I),
    re.compile(r"^\d+%$"),
    re.compile(r"^would take again$", re.I),
    re.compile(r"^level of difficulty$", re.I),
    re.compile(r"^(awesome|great|good|ok|awful) \d$", re.I),
    re.compile(r"^\d+$"),
    re.compile(r"^for credit:", re.I),
    re.compile(r"^attendance:", re.I),
    re.compile(r"^would take again:", re.I),
    re.compile(r"^grade:", re.I),
    re.compile(r"^textbook:", re.I),
    re.compile(r"^(quality|difficulty)$", re.I),
    re.compile(r"^[a-z]{3,4} \d{1,2}(st|nd|rd|th), \d{4}$", re.I),
    re.compile(
        r"^(amazing lectures|inspirational|hilarious|caring|respected|lecture heavy|"
        r"test heavy|tough grader|get ready to read|lots of homework|participation matters|"
        r"gives good feedback|clear grading criteria|accessible outside class|extra credit|"
        r"beware of pop quizzes|skip class\? you won\'t pass\.|group projects|"
        r"so many papers)$",
        re.I,
    ),
]

TAG_WORDS = {
    "amazing lectures",
    "inspirational",
    "hilarious",
    "caring",
    "respected",
    "lecture heavy",
    "test heavy",
    "tough grader",
    "get ready to read",
    "lots of homework",
    "participation matters",
    "gives good feedback",
    "clear grading criteria",
    "accessible outside class",
    "extra credit",
    "beware of pop quizzes",
    "helpful",
}


def load_documents(documents_dir: Path = DOCUMENTS_DIR) -> dict[str, str]:
    """Load all .txt documents from the documents directory."""
    documents: dict[str, str] = {}
    for path in sorted(documents_dir.glob("*.txt")):
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
        if text:
            documents[path.name] = text
    return documents


def save_raw_documents(documents: dict[str, str], raw_dir: Path = RAW_DIR) -> None:
    raw_dir.mkdir(parents=True, exist_ok=True)
    for name, text in documents.items():
        (raw_dir / name).write_text(text, encoding="utf-8")


def extract_professor_name(raw_text: str, source_name: str) -> str:
    """Extract professor name from the RMP header or fall back to filename."""
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    for index, line in enumerate(lines):
        if line.lower().startswith("professor in the") and index > 0:
            candidate = lines[index - 1]
            if candidate not in {"/ 5"} and not re.fullmatch(r"[\d.%]+", candidate):
                return candidate

    for line in lines:
        if line.lower().startswith("overall quality"):
            continue
        if line in {"/ 5"} or re.fullmatch(r"[\d.]+%?", line):
            continue
        if line.lower().startswith("professor in the"):
            continue
        if line.lower() in {"would take again", "level of difficulty"}:
            continue
        if re.fullmatch(r"\d+(\.\d+)?", line):
            continue
        return line

    return source_name.replace("_", " ").replace(".txt", "").replace("  ", " ").title()


def _is_boilerplate(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return True
    lowered = stripped.lower()
    if lowered in BOILERPLATE_LINES:
        return True
    return any(pattern.search(stripped) for pattern in BOILERPLATE_PATTERNS)


def parse_reviews(raw_text: str, source_name: str) -> list[str]:
    """Parse RMP export text into structured review blocks."""
    professor = extract_professor_name(raw_text, source_name)
    lines = [line.strip() for line in raw_text.splitlines()]
    reviews: list[str] = []
    i = 0

    while i < len(lines):
        if lines[i].lower() != "quality":
            i += 1
            continue

        block: list[str] = []
        i += 1
        if i < len(lines) and re.fullmatch(r"\d\.\d", lines[i]):
            quality = lines[i]
            i += 1
        else:
            i += 1
            continue

        difficulty = "N/A"
        if i < len(lines) and lines[i].lower() == "difficulty" and i + 1 < len(lines):
            difficulty = lines[i + 1]
            i += 2

        course = "Unknown course"
        if i < len(lines) and not _is_boilerplate(lines[i]):
            course = lines[i]
            i += 1

        while i < len(lines):
            line = lines[i]
            if line.lower() == "quality":
                break
            if _is_boilerplate(line):
                i += 1
                continue
            if line.lower() in TAG_WORDS:
                i += 1
                continue
            block.append(line)
            i += 1

        review_text = " ".join(block).strip()
        if review_text:
            reviews.append(
                f"Professor: {professor}. Course: {course}. "
                f"Quality rating: {quality}/5. Difficulty: {difficulty}/5. "
                f"Review: {review_text}"
            )

    return reviews


def clean_document(raw_text: str, source_name: str) -> str:
    """Convert noisy RMP export text into structured review paragraphs."""
    reviews = parse_reviews(raw_text, source_name)
    if not reviews:
        cleaned_lines = [
            line.strip()
            for line in raw_text.splitlines()
            if line.strip() and not _is_boilerplate(line)
        ]
        return "\n\n".join(cleaned_lines)
    return "\n\n".join(reviews)


def clean_all_documents(documents: dict[str, str]) -> dict[str, str]:
    cleaned = {
        name: clean_document(text, name) for name, text in documents.items()
    }
    CLEANED_DIR.mkdir(parents=True, exist_ok=True)
    for name, text in cleaned.items():
        (CLEANED_DIR / name).write_text(text, encoding="utf-8")
    return cleaned


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split cleaned text into overlapping chunks, preferring paragraph boundaries."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    if not paragraphs:
        return []

    chunks: list[str] = []
    current = ""

    for paragraph in paragraphs:
        candidate = f"{current}\n\n{paragraph}".strip() if current else paragraph
        if len(candidate) <= chunk_size:
            current = candidate
            continue

        if current:
            chunks.extend(_split_with_overlap(current, chunk_size, overlap))
        if len(paragraph) <= chunk_size:
            current = paragraph
        else:
            chunks.extend(_split_with_overlap(paragraph, chunk_size, overlap))
            current = ""

    if current:
        chunks.extend(_split_with_overlap(current, chunk_size, overlap))

    return [chunk for chunk in chunks if chunk.strip()]


def _split_with_overlap(text: str, chunk_size: int, overlap: int) -> list[str]:
    if len(text) <= chunk_size:
        return [text]

    separators = ["\n\n", ". ", "\n", " "]
    chunks: list[str] = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = min(start + chunk_size, text_len)
        if end < text_len:
            split_at = -1
            window = text[start:end]
            for separator in separators:
                idx = window.rfind(separator)
                if idx > chunk_size // 3:
                    split_at = idx + len(separator)
                    break
            if split_at != -1:
                end = start + split_at

        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)

        if end >= text_len:
            break
        start = max(end - overlap, start + 1)

    return chunks


def build_chunks(
    cleaned_documents: dict[str, str],
    raw_documents: dict[str, str] | None = None,
) -> list[dict]:
    """Create chunk records with source metadata."""
    records: list[dict] = []
    raw_documents = raw_documents or {}
    for source_name, text in cleaned_documents.items():
        professor = extract_professor_name(
            raw_documents.get(source_name, text),
            source_name,
        )
        for index, chunk in enumerate(chunk_text(text)):
            records.append(
                {
                    "id": f"{source_name.replace('.txt', '')}_chunk{index}",
                    "text": chunk,
                    "source": source_name,
                    "chunk_index": index,
                    "professor": professor,
                }
            )
    return records


def run_ingestion(
    documents_dir: Path = DOCUMENTS_DIR,
    chunks_path: Path = CHUNKS_PATH,
) -> list[dict]:
    """End-to-end ingestion pipeline."""
    documents = load_documents(documents_dir)
    save_raw_documents(documents)
    cleaned = clean_all_documents(documents)
    chunks = build_chunks(cleaned, raw_documents=documents)
    chunks_path.parent.mkdir(parents=True, exist_ok=True)
    chunks_path.write_text(json.dumps(chunks, indent=2), encoding="utf-8")
    return chunks


if __name__ == "__main__":
    records = run_ingestion()
    print(f"Loaded documents: {len(load_documents())}")
    print(f"Total chunks: {len(records)}")
    print("\nSample chunks:\n")
    for record in records[:5]:
        print(f"[{record['source']} | chunk {record['chunk_index']}]")
        print(record["text"][:400])
        print("-" * 80)
