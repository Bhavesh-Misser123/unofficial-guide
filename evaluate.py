"""Run evaluation questions and print structured results."""

from __future__ import annotations

import json

from query import ask

EVALUATION_QUESTIONS = [
    {
        "question": "What do students say about John Bechtold's ODE class?",
        "expected": (
            "Students praise Bechtold's ODE teaching strongly — reviews call him "
            "'GOAT' and 'HIM,' say ODEs are taught the correct way, and describe his "
            "honors ODE class as enjoyable and life-changing."
        ),
    },
    {
        "question": "What complaints do students have about Bruce Bukiet's Calculus 3 lectures?",
        "expected": (
            "Students complain that Bukiet drones during lectures, teaches straight from "
            "Pearson, does not explain concepts clearly, and that they had to learn the "
            "material on their own through YouTube or self-study."
        ),
    },
    {
        "question": "Does Yassine Boubendir use Canvas for grades?",
        "expected": (
            "Multiple reviews say Boubendir does not use Canvas, so students often "
            "cannot see their grades until the end of the semester."
        ),
    },
    {
        "question": "What do students say about Kristin Carfora's quizzes?",
        "expected": (
            "Reviews are mixed but specific: some students say her quizzes can be hard "
            "and affect your grade a lot, while others describe them as simple, fair, "
            "and good preparation for exams."
        ),
    },
    {
        "question": "What do students say about Michael Booty's grading?",
        "expected": (
            "Students describe Booty as a tough grader who often does not give partial "
            "credit on homework, though some reviews mention generous end-of-semester "
            "curving and that office hours can help."
        ),
    },
]


def main() -> None:
    results = []
    for item in EVALUATION_QUESTIONS:
        result = ask(item["question"])
        results.append(
            {
                "question": item["question"],
                "expected_answer": item["expected"],
                "system_response": result["answer"],
                "sources": result["sources"],
                "retrieved_chunks": [
                    {
                        "source": chunk["source"],
                        "distance": chunk["distance"],
                        "text": chunk["text"],
                    }
                    for chunk in result["chunks"]
                ],
            }
        )

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
