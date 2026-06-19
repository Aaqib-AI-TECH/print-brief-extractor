"""Print brief extractor (local GGUF, free, no API key, no download).

Loads a local GGUF model with llama-cpp-python (e.g. the split
qwen2.5-7b-instruct q4_k_m files you already have) and uses it to classify the
job type and extract structured fields. Output is constrained to the JSON schema
with a GBNF grammar, so every response is valid JSON, then validated against the
PrintBrief model.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from schema import PrintBrief, EXTRACTION_JSON_SCHEMA

# Point this at the FIRST part of your GGUF (the loader picks up the rest of a
# split automatically). Override with MODEL_PATH.
DEFAULT_MODEL_PATH = (
    r"C:\Users\e16008577\Downloads\RP72026\LLMPAPER\models\qwen2.5-7b"
    r"\qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf"
)
MODEL_PATH = os.environ.get("MODEL_PATH", DEFAULT_MODEL_PATH)

# GPU offload. -1 puts as many layers as possible on the GPU. A 7B q4 model fits
# comfortably in 6GB, so the whole thing should run on your RTX 4050.
N_GPU_LAYERS = int(os.environ.get("N_GPU_LAYERS", "-1"))
N_CTX = int(os.environ.get("N_CTX", "4096"))

SYSTEM_PROMPT = (
    "You are a production assistant in a commercial print shop. "
    "You read messy customer briefs (emails, notes, phone messages) and pull out "
    "the order details a quoting team needs, returning them as a single JSON object. "
    "Rules: "
    "1) Only record what the brief actually states. If a field is not mentioned, use null. "
    "Do not invent sizes, weights or finishes that are not there. "
    "2) 'Full colour' means CMYK. 'Mono' or 'black only' means Black and White. "
    "A named Pantone or spot colour means Pantone. If colour is not mentioned, use 'unknown'. "
    "3) Leaflets count as flyers. Any folded or bound multi page item is a brochure. "
    "Posters, stickers and anything else that does not fit the four categories is 'other'. "
    "4) quantity is the total number of finished items as an integer. Sum multiple sets."
)

# Loaded once and reused across calls.
_LLM = None


def _load():
    global _LLM
    if _LLM is None:
        from llama_cpp import Llama

        if not Path(MODEL_PATH).exists():
            raise RuntimeError(
                f"Model file not found: {MODEL_PATH}\n"
                "Set MODEL_PATH to the first part of your GGUF, e.g. in PowerShell:\n"
                '  $env:MODEL_PATH = "C:\\...\\qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf"'
            )

        _LLM = Llama(
            model_path=MODEL_PATH,
            n_gpu_layers=N_GPU_LAYERS,
            n_ctx=N_CTX,
            verbose=False,
        )
    return _LLM


def extract_brief(text: str) -> PrintBrief:
    """Extract a structured PrintBrief from raw brief text using the local GGUF model."""
    llm = _load()
    response = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Customer brief:\n\n{text}"},
        ],
        response_format={
            "type": "json_object",
            "schema": EXTRACTION_JSON_SCHEMA,
        },
        temperature=0.0,
        max_tokens=512,
    )
    content = response["choices"][0]["message"]["content"]
    return PrintBrief.model_validate_json(content)


def load_brief_text(path: str | Path) -> str:
    """Read brief text from a .txt or .pdf file."""
    path = Path(path)
    if path.suffix.lower() == ".pdf":
        import pdfplumber

        with pdfplumber.open(path) as pdf:
            return "\n".join(page.extract_text() or "" for page in pdf.pages)
    return path.read_text(encoding="utf-8")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Extract structured fields from one print brief.")
    parser.add_argument("source", help="Path to a .txt or .pdf brief, or raw text in quotes.")
    args = parser.parse_args()

    brief_text = load_brief_text(args.source) if Path(args.source).exists() else args.source
    result = extract_brief(brief_text)
    print(json.dumps(result.model_dump(mode="json"), indent=2))
