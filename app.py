"""Gradio web interface for The Unofficial Guide."""

import gradio as gr

from query import ask


def handle_query(question: str) -> tuple[str, str, str]:
    if not question.strip():
        return "", "", "Enter a question about NJIT math professors."

    result = ask(question.strip())
    sources = "\n".join(f"• {source}" for source in result["sources"])
    retrieved = "\n\n".join(
        f"[{idx}] {chunk['source']} (distance: {chunk['distance']:.3f})\n{chunk['text']}"
        for idx, chunk in enumerate(result["chunks"], start=1)
    )
    return result["answer"], sources, retrieved


with gr.Blocks(title="The Unofficial Guide — NJIT Math Professors") as demo:
    gr.Markdown(
        """
        # The Unofficial Guide
        Ask plain-language questions about **NJIT math professors** using student reviews
        from Rate My Professors. Answers are grounded in retrieved review excerpts and
        include source attribution.
        """
    )
    question = gr.Textbox(
        label="Your question",
        placeholder="Example: What do students say about John Bechtold's ODE class?",
        lines=2,
    )
    ask_button = gr.Button("Ask", variant="primary")
    answer = gr.Textbox(label="Answer", lines=8)
    sources = gr.Textbox(label="Retrieved from", lines=4)
    retrieved = gr.Textbox(label="Top retrieved chunks", lines=10)

    ask_button.click(handle_query, inputs=question, outputs=[answer, sources, retrieved])
    question.submit(handle_query, inputs=question, outputs=[answer, sources, retrieved])

if __name__ == "__main__":
    demo.launch()
