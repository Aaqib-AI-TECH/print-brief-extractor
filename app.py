"""Gradio app for the print brief extractor.

Paste a brief or upload a .txt / .pdf, and the app returns the classified job
type and the extracted order fields as a table plus raw JSON.

Usage:
    python app.py
"""

from __future__ import annotations

import json

import gradio as gr

from schema import ALL_FIELDS
from extractor import extract_brief, load_brief_text

EXAMPLE = (
    "Hi, we need 500 business cards for our new sales hire. Double sided, full "
    "colour, 350gsm silk with a matt laminate finish. Standard size 85x55mm. "
    "Need them by Friday 27th June, we'll collect from the shop. Cheers, Dave"
)


def run(text: str, file) -> tuple[str, list[list[str]], str]:
    if file is not None:
        text = load_brief_text(file.name)
    if not text or not text.strip():
        return "No brief provided.", [], "{}"

    brief = extract_brief(text)
    data = brief.model_dump(mode="json")

    job_type = data.get("job_type", "unknown")
    rows = [[f, "" if data.get(f) is None else str(data.get(f))] for f in ALL_FIELDS]
    pretty = json.dumps(data, indent=2)
    return f"Classified as: {job_type}", rows, pretty


with gr.Blocks(title="Print Brief Extractor") as demo:
    gr.Markdown(
        "# Print Brief Extractor\n"
        "Turn an unstructured print order or brief into a classified job type and "
        "structured order fields. Paste text below or upload a .txt or .pdf file."
    )
    with gr.Row():
        with gr.Column():
            text_in = gr.Textbox(label="Paste brief", lines=10, value=EXAMPLE)
            file_in = gr.File(label="...or upload .txt / .pdf", file_types=[".txt", ".pdf"])
            run_btn = gr.Button("Extract", variant="primary")
        with gr.Column():
            label_out = gr.Markdown()
            table_out = gr.Dataframe(
                headers=["Field", "Value"], label="Extracted fields", wrap=True
            )
            json_out = gr.Code(label="Raw JSON", language="json")

    run_btn.click(run, inputs=[text_in, file_in], outputs=[label_out, table_out, json_out])


if __name__ == "__main__":
    demo.launch()
