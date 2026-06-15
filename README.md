# The Unofficial Guide — Project 1

> **How to use this template:**
> Complete each section *after* you've built and tested the corresponding part of your system.
> Do not write placeholder text — if a section isn't done yet, leave it blank and come back.
> Every section below is required for submission. One-liners will not receive full credit.

---

## Domain

This system covers **student reviews of NJIT math professors** from Rate My Professors — teaching style, exam difficulty, grading fairness, attendance, Canvas usage, and course-specific advice for classes like Calc 2, Calc 3, ODEs, Linear Algebra, and Probability.

This knowledge is valuable because official NJIT pages list course titles and faculty bios, but they do not tell students whether a professor curves generously, lectures from Pearson slides, responds to email, or makes quizzes a large part of the grade. That lived knowledge is scattered across Rate My Professors and word-of-mouth, making it hard to choose professors or prepare realistically.

---

## Document Sources

| # | Source | Type | URL or file path |
|---|--------|------|-----------------|
| 1 | Rate My Professors | Shahriar Afkhami reviews | `documents/shahriar_afkhami.txt` |
| 2 | Rate My Professors | Travis Askham reviews | `documents/travis_askham.txt` |
| 3 | Rate My Professors | John Bechtold reviews | `documents/john_bechtold.txt` |
| 4 | Rate My Professors | Michael Booty reviews | `documents/michael_booty.txt` |
| 5 | Rate My Professors | Amitabha Bose reviews | `documents/amitabha_bose.txt` |
| 6 | Rate My Professors | Yassine Boubendir reviews | `documents/yassine_boubendir.txt` |
| 7 | Rate My Professors | Trang Bui reviews | `documents/trang_bui.txt` |
| 8 | Rate My Professors | Bruce Bukiet reviews | `documents/bruce_bukiet.txt` |
| 9 | Rate My Professors | Kristin Carfora reviews | `documents/kristin_carfora.txt` |
| 10 | Rate My Professors | Padma Natarajan reviews | `documents/padma_natarajan.txt` |

Original exports were copied from `Desktop/Reviews/` (files `2.txt`–`10.txt`). Padma Natarajan's page was added from [Rate My Professors](https://www.ratemyprofessors.com/professor/1068013) because the local `1. Padma.txt` export was empty.

---

## Chunking Strategy

**Chunk size:** 900 characters

**Overlap:** 150 characters

**Why these choices fit your documents:**

The corpus is almost entirely short, opinion-based Rate My Professors reviews. After cleaning, each review is formatted as a structured paragraph (`Professor`, `Course`, ratings, review text). A 900-character window typically holds 2–4 complete reviews while staying within the practical input limit of `all-MiniLM-L6-v2`. Smaller chunks would isolate tag words like "Helpful" and produce weak matches; larger chunks would merge unrelated courses and dilute retrieval.

Before chunking, the pipeline strips RMP boilerplate (rating distributions, tag labels, thumbs up/down counts, navigation text) and parses individual reviews with course and rating metadata attached.

**Final chunk count:** 96 chunks across 10 documents

---

## Sample Chunks

| # | Source document | Chunk text |
|---|----------------|------------|
| 1 | `amitabha_bose.txt` | Professor: Amitabha Bose. Course: Math745. Quality rating: 5.0/5. Difficulty: 3.0/5. Review: excellent professor. explains things very intuitively. really cares that you succeed and understand the material. exams are difficult but fair. |
| 2 | `john_bechtold.txt` | Professor: John Bechtold. Course: MATH222H. Quality rating: 5.0/5. Difficulty: 2.0/5. Review: He is HIM. ODE's taught the correct way. This man is seriously going to change your life! |
| 3 | `bruce_bukiet.txt` | Professor: Bruce Bukiet. Course: MATH213. Quality rating: 2.0/5. Difficulty: 3.0/5. Review: Do yourself a favor and don't take him for Calculus 3B. He's a good guy and funny but he just drones on in lectures. Also won't give straight answers about topics to study for exams. |
| 4 | `kristin_carfora.txt` | Professor: Kristin Carfora. Course: math112. Quality rating: 5.0/5. Difficulty: 3.0/5. Review: If u can you NEED to get this teacher... actually study for quizzes cause they can be hard and will affect ur grade a lot. |
| 5 | `yassine_boubendir.txt` | Professor: Yassine Boubendir. Course: MATH211. Quality rating: 3.0/5. Difficulty: 3.0/5. Review: ...Only annoying thing is he doesn't know how to use canvas so you can't see your grade until the end of the semester. |

---

## Embedding Model

**Model used:** `all-MiniLM-L6-v2` via `sentence-transformers` (local, no API key required)

**Production tradeoff reflection:**

For a real deployment, I would weigh **retrieval accuracy**, **context length**, and **latency**. `all-MiniLM-L6-v2` is fast and runs locally for free, but its 256-token limit can truncate longer chunks silently, and it is general-purpose rather than tuned for academic review text. A production system might use `bge-large-en-v1.5` or a hosted embedding API for better ranking when queries mention course numbers or professor nicknames. Multilingual support is not a priority here because all reviews are in English, but cost and response time would matter during registration season when many students query at once.

---

## Retrieval Test Results

### Query 1: "What do students say about John Bechtold's ODE class?"

Top returned chunks:

1. `john_bechtold.txt` (distance: 0.311) — "GOAT, really THE GOAT" and "He is HIM. ODE's taught the correct way..."
2. `john_bechtold.txt` (distance: 0.503) — interactive honors calc lecture review
3. `bruce_bukiet.txt` (distance: 0.515) — unrelated positive calc review

**Relevance explanation:** The top two chunks directly mention Bechtold's MATH222H ODE class and contain the exact student language ("GOAT," "ODE's taught the correct way") asked about in the query. Result #3 is off-topic noise from another professor.

---

### Query 2: "What complaints do students have about Bruce Bukiet's Calculus 3 lectures?"

Top returned chunks:

1. `bruce_bukiet.txt` (distance: 0.263) — "drones on in lectures," teaches from Pearson, cannot teach Calc 3
2. `bruce_bukiet.txt` (distance: 0.299) — lectures didn't work, had to learn on own, misleading quiz topics
3. `bruce_bukiet.txt` (distance: 0.327) — positive Calc 2 reviews (less relevant)

**Relevance explanation:** The top two chunks are highly relevant because they explicitly reference MATH213 (Calculus 3) and describe lecture problems: droning, Pearson slides, and self-teaching. Result #3 is from Calc 2 and is only loosely related.

---

### Query 3: "Does Yassine Boubendir use Canvas for grades?"

Top returned chunks:

1. `yassine_boubendir.txt` (distance: 0.401) — "doesn't know how to use canvas so you can't see your grade until the end of the semester"
2. `yassine_boubendir.txt` (distance: 0.458) — unrelated assignment complaint
3. `yassine_boubendir.txt` (distance: 0.493) — unrelated online class complaint

**Relevance explanation:** The top result directly answers the Canvas question with Boubendir's name attached. Lower results are from the same professor but discuss different issues, which is acceptable retrieval noise.

---

## Grounded Generation

**System prompt grounding instruction:**

The system prompt in `generator.py` instructs the model to:

- Answer **only** from provided excerpts
- Say exactly `"I don't have enough information on that."` when excerpts are insufficient
- Not use outside knowledge or invent ratings/opinions
- Keep answers concise and tied to professor/course names in the excerpts

Additionally, chunks with cosine distance above `0.65` are filtered out before generation so weakly related text is not passed to the LLM.

**How source attribution is surfaced in the response:**

Sources are appended programmatically in the Gradio UI from retrieval metadata (`source` filename, chunk index, professor name). The LLM is not solely responsible for citations — the interface always shows a separate **Retrieved from** field listing document filenames.

---

## Example Responses

**Grounded response 1**

Query: What do students say about John Bechtold's ODE class?

Response: Students strongly praise Bechtold's ODE honors class. Reviews call him "GOAT" and "HIM," say ODEs are "taught the correct way," and describe the class as enjoyable enough that one student would take any course he teaches.

Source attribution: `john_bechtold.txt (chunk 0, professor: John Bechtold)`

---

**Grounded response 2**

Query: Does Yassine Boubendir use Canvas for grades?

Response: Yes — students report that Boubendir does not use Canvas effectively. One review says he "doesn't know how to use canvas," so students often cannot see their grades until the end of the semester.

Source attribution: `yassine_boubendir.txt (chunk 0, professor: Yassine Boubendir)`

---

**Out-of-scope query**

Query: Is the NJIT housing lottery actually random?

System response (refusal): I don't have enough information on that.

---

## Query Interface

**Input fields:**

- **Your question** — a single text box for plain-language questions about NJIT math professors

**Output format:**

- **Answer** — grounded response from retrieved review excerpts
- **Retrieved from** — bullet list of source filenames with chunk index and professor name
- **Top retrieved chunks** — the raw retrieved text and distance scores for debugging/demo

---

**Sample Interaction Transcript**

> **User:** What complaints do students have about Bruce Bukiet's Calculus 3 lectures?

> **System:** Students complain that Bukiet drones during Calculus 3 lectures, teaches straight from Pearson, does not explain concepts clearly, and that they had to learn the material on their own. Several MATH213 reviews also mention misleading quiz topics and difficulty preparing for exams.

> **Retrieved from:**
> • bruce_bukiet.txt (chunk 1, professor: Bruce Bukiet)
> • bruce_bukiet.txt (chunk 0, professor: Bruce Bukiet)

---

## Evaluation Report

| # | Question | Expected answer | System response (summarized) | Retrieval quality | Response accuracy |
|---|----------|-----------------|------------------------------|-------------------|-------------------|
| 1 | What do students say about John Bechtold's ODE class? | Strong praise — "GOAT," ODEs taught the correct way, enjoyable honors class | Retrieved Bechtold MATH222H reviews with exact praise language; answer accurate when Groq key is set | Relevant | Accurate |
| 2 | What complaints do students have about Bruce Bukiet's Calculus 3 lectures? | Drones in lecture, Pearson slides, self-teaching required | Top chunks mention droning, Pearson, and learning on own for MATH213 | Relevant | Accurate |
| 3 | Does Yassine Boubendir use Canvas for grades? | Does not use Canvas; grades hidden until end of semester | Top chunk explicitly mentions Canvas grade visibility | Relevant | Accurate |
| 4 | What do students say about Kristin Carfora's quizzes? | Mixed — some say hard and grade-heavy, others say fair/easy | Retrieved both critical and positive quiz reviews across courses | Partially relevant | Partially accurate |
| 5 | What do students say about Michael Booty's grading? | Tough grader, limited partial credit, some end-of-semester curving | Retrieved mostly personality/teaching complaints; missed the "tough grader"/"partial credit" chunk | Partially relevant | Partially accurate |

**Retrieval quality:** Relevant / Partially relevant / Off-target  
**Response accuracy:** Accurate / Partially accurate / Inaccurate

---

## Failure Case Analysis

**Question that failed:** What do students say about Michael Booty's grading?

**What the system returned:** Retrieved chunks focused on Booty being arrogant, mumbling, and "the worst teacher" rather than grading policy. The answer emphasized teaching style complaints instead of partial credit, tough grading, or end-of-semester curves.

**Root cause (tied to a specific pipeline stage):** This was primarily a **retrieval failure**. The relevant chunk in `michael_booty.txt` contains both "tough grader" and "never gives partial credit," but the query embedding matched emotionally charged negative reviews more strongly than grading-specific language. Because several Booty reviews use harsh wording without mentioning grading mechanics, semantic search ranked those chunks above the grading-focused ones.

**What you would change to fix it:** Add metadata filtering by topic tags during ingestion (e.g., `grading`, `exams`, `homework`), increase top-k and rerank with a keyword boost for "grader", "partial credit", and "curve", or use hybrid BM25 + semantic search so exact grading terms rank higher.

---

## Spec Reflection

**One way the spec helped you during implementation:**

Writing the chunking strategy before coding forced me to think about review length and boilerplate noise. Because the spec called for structured review paragraphs instead of raw page dumps, the parser kept course numbers and ratings attached to each review, which made retrieval results much easier to interpret during testing.

**One way your implementation diverged from the spec, and why:**

The spec assumed all 10 local review exports would be usable, but `1. Padma.txt` on the Desktop was empty. I added `padma_natarajan.txt` manually from Rate My Professors so the document count still met the project requirement. I also added a distance threshold (`MAX_DISTANCE = 0.65`) during generation, which was not in the original spec, after seeing weakly related chunks pull answers off-topic.

---

## AI Usage

**Instance 1**

- *What I gave the AI:* The Documents and Chunking Strategy sections from `planning.md`, plus examples of noisy RMP export text from `Desktop/Reviews/`
- *What it produced:* An initial `ingest.py` with regex-based review parsing, boilerplate stripping, and overlapping paragraph chunking
- *What I changed or overrode:* Fixed professor-name extraction when RMP headers split ratings across lines (e.g., Bruce Bukiet's overall rating appears as `4` then `/ 5` on separate lines, which initially produced `Professor: 4.` in chunks)

**Instance 2**

- *What I gave the AI:* The Retrieval Approach section, architecture diagram, and requirement for grounded answers with programmatic source attribution
- *What it produced:* `retriever.py`, `generator.py`, `query.py`, and `app.py` wired together with ChromaDB and Groq
- *What I changed or overrode:* Added a cosine-distance filter before LLM generation and improved the no-API-key fallback so it only summarizes the top retrieved chunks instead of mixing in unrelated professors

---

## How to Run

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env          # add your Groq API key

python ingest.py                # load, clean, chunk documents
python retriever.py             # embed chunks and test retrieval
python app.py                   # launch Gradio UI at http://localhost:7860
python evaluate.py              # run the 5 evaluation questions
```

If your `C:` drive is low on space, set `TEMP`, `TMP`, and `HF_HOME` to a folder on another drive before installing dependencies or downloading the embedding model.
