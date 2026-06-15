# Project 1 Planning: The Unofficial Guide

> Write this document before you write any pipeline code.
> Your spec and architecture diagram are what you'll use to direct AI tools (Claude, Copilot, etc.) to generate your implementation — the more specific they are, the more useful the generated code will be.
> Update the Retrieval Approach and Chunking Strategy sections if you change your approach during implementation.
> Update this file before starting any stretch features.

---

## Domain

This system covers **student reviews of NJIT math professors** collected from Rate My Professors. The domain includes teaching style, exam difficulty, grading fairness, attendance expectations, and course-specific advice (Calc 2, ODEs, Linear Algebra, Probability, etc.).

This knowledge is valuable because official NJIT course descriptions and faculty pages list titles and research areas, but they do not tell students whether a professor curves generously, lectures from Pearson slides, responds to email, or makes quizzes disproportionately important. That lived knowledge is scattered across Rate My Professors and word-of-mouth, making it hard for students to choose professors or prepare realistically for a course.

---

## Documents

| # | Source | Description | URL or location |
|---|--------|-------------|-----------------|
| 1 | Rate My Professors | Shahriar Afkhami reviews | `documents/shahriar_afkhami.txt` (copied from RMP export) |
| 2 | Rate My Professors | Travis Askham reviews | `documents/travis_askham.txt` |
| 3 | Rate My Professors | John Bechtold reviews | `documents/john_bechtold.txt` |
| 4 | Rate My Professors | Michael Booty reviews | `documents/michael_booty.txt` |
| 5 | Rate My Professors | Amitabha Bose reviews | `documents/amitabha_bose.txt` |
| 6 | Rate My Professors | Yassine Boubendir reviews | `documents/yassine_boubendir.txt` |
| 7 | Rate My Professors | Trang Bui reviews | `documents/trang_bui.txt` |
| 8 | Rate My Professors | Bruce Bukiet reviews | `documents/bruce_bukiet.txt` |
| 9 | Rate My Professors | Kristin Carfora reviews | `documents/kristin_carfora.txt` |
| 10 | Rate My Professors | Padma Natarajan reviews | `documents/padma_natarajan.txt` |

Original raw exports were collected in `Desktop/Reviews/` before being copied into `documents/`.

---

## Chunking Strategy

**Chunk size:** 900 characters

**Overlap:** 150 characters

**Reasoning:**

The corpus is almost entirely short, opinion-based Rate My Professors reviews. Each review is typically 100–350 characters once cleaned, but the raw exports include repeated site boilerplate (rating distributions, tag lines, thumbs up/down counts). After cleaning, reviews are joined as structured paragraphs in the format:

`Professor: X. Course: Y. Quality rating: ... Review: ...`

A 900-character window usually holds 2–4 complete reviews while staying within the 256-token practical limit of `all-MiniLM-L6-v2`. Smaller chunks (200–300 characters) would isolate tag words like "Helpful" or "Lecture heavy" and produce weak semantic matches. Larger chunks would merge unrelated reviews from different courses and dilute retrieval.

Overlap of 150 characters helps when a review is split near the end of a chunk boundary — for example, when a sentence about exam difficulty continues into the next chunk.

The splitter first respects paragraph boundaries (`\n\n`), then falls back to sentence and word boundaries before hard character cuts.

---

## Retrieval Approach

**Embedding model:** `all-MiniLM-L6-v2` via `sentence-transformers` (local, no API key)

**Top-k:** 5

**Production tradeoff reflection:**

For a real deployment with more users and longer documents, I would weigh **retrieval accuracy**, **context length**, and **latency**. `all-MiniLM-L6-v2` is fast and free to run locally, but its 256-token limit can truncate longer chunks silently. A production system might use `bge-large-en-v1.5` or an OpenAI embedding model for better ranking on academic language, especially when queries mention professor nicknames or course numbers. Multilingual support is less important here because the reviews are English-only, but latency and hosting cost matter if the app serves many concurrent students during registration season.

---

## Evaluation Plan

| # | Question | Expected answer |
|---|----------|-----------------|
| 1 | What do students say about John Bechtold's ODE class? | Students strongly praise Bechtold's ODE teaching — reviews call him "GOAT" / "HIM," say ODEs are taught the correct way, and describe his honors ODE class as enjoyable and transformative. |
| 2 | What complaints do students have about Bruce Bukiet's Calculus 3 lectures? | Students say Bukiet drones in lecture, teaches from Pearson, does not explain concepts clearly, and that they had to learn the course on their own. |
| 3 | Does Yassine Boubendir use Canvas for grades? | Multiple reviews say Boubendir does not use Canvas, so students often cannot see grades until the end of the semester. |
| 4 | What do students say about Kristin Carfora's quizzes? | Reviews say her quizzes can be hard and heavily affect the grade, but other reviews describe them as simple, fair, and good exam preparation. |
| 5 | What do students say about Michael Booty's grading? | Students describe Booty as a tough grader with limited partial credit on homework, though some mention generous end-of-semester curving and useful office hours. |

---

## Anticipated Challenges

1. **Noisy RMP exports:** Copied RMP pages include navigation text, tag labels, and repeated professor metadata. If cleaning misses these lines, retrieval can match generic words like "Helpful" instead of substantive review content. I plan to strip boilerplate before chunking and inspect sample chunks manually.

2. **Professor/course ambiguity:** Several professors teach multiple courses with very different reviews (for example, Booty has both harsh and positive reviews across MATH211 and MATH480). A query about "grading" may retrieve a chunk from the wrong course unless the chunk text keeps course metadata attached to each review.

3. **Chunk boundary splits:** A key fact like "does not use Canvas" could be separated from the professor name if parsing fails. Overlap and structured review formatting reduce this risk.

---

## Architecture

```mermaid
flowchart LR
    A[documents/*.txt] --> B[ingest.py\nload + clean RMP text]
    B --> C[ingest.py\nchunk_text\n900 chars / 150 overlap]
    C --> D[retriever.py\nall-MiniLM-L6-v2 embeddings]
    D --> E[(ChromaDB\nnjit_math_reviews)]
    F[User query] --> G[retriever.py\nsemantic search top-k=5]
    E --> G
    G --> H[generator.py\nGroq llama-3.3-70b-versatile]
    H --> I[app.py\nGradio UI\nanswer + sources]
```

Pipeline stages:

1. **Document Ingestion** — `ingest.py` loads `.txt` files from `documents/`
2. **Chunking** — `ingest.py` structured review parser + overlapping chunks
3. **Embedding + Vector Store** — `retriever.py` + `sentence-transformers` + `ChromaDB`
4. **Retrieval** — cosine similarity search, top-k = 5
5. **Generation** — `generator.py` grounded prompt + `Groq` LLM + source list in `query.py`

---

## AI Tool Plan

**Milestone 3 — Ingestion and chunking:**

- Tool: Cursor / Claude
- Input: Documents section, Chunking Strategy section, architecture diagram, project requirements for cleaning RMP boilerplate
- Expected output: `ingest.py` with `load_documents()`, `clean_document()`, `chunk_text()`, and a CLI that prints 5 sample chunks
- Verification: Run `python ingest.py`, confirm chunks contain full reviews with professor + course metadata and no HTML/boilerplate fragments

**Milestone 4 — Embedding and retrieval:**

- Tool: Cursor / Claude
- Input: Retrieval Approach section, architecture diagram, chunk JSON format from Milestone 3
- Expected output: `retriever.py` with `embed_and_store()` and `retrieve()` using ChromaDB persistent storage
- Verification: Run retrieval on 3 evaluation questions; top distances should be below ~0.5 and mention the correct professor/course

**Milestone 5 — Generation and interface:**

- Tool: Cursor / Claude
- Input: Grounding requirements, Groq model choice, Gradio skeleton from project instructions, `query.py` interface contract
- Expected output: `generator.py`, `query.py`, and `app.py` with grounded answers and programmatic source attribution
- Verification: Ask an in-scope question (sources cited), an out-of-scope question (refusal), and one evaluation question from `planning.md`
