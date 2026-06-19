# Print Brief Extractor

An LLM document-understanding pipeline that turns an unstructured print order or
brief into a classified job type and a set of structured order fields, with a
proper evaluation against synthetic ground truth.

## Problem

Commercial print shops receive orders as free text: emails, scribbled notes,
forwarded threads, voicemail transcripts. A human has to read each one, work out
what is being asked for, and key the details into a quoting system. This is slow,
inconsistent, and the bottleneck before any quote can go out. The task is to read
that mess and produce clean, structured order data automatically.

## Approach

The pipeline does two jobs in a single LLM call:

1. Classifies the brief into one of four job types: business cards, flyers,
   brochure, banner, with an "other" catch-all for posters, stickers and the
   like.
2. Extracts eleven structured order fields: product, quantity, size, paper stock,
   GSM, finish, colour mode, deadline, delivery, and contact.

The output is constrained by a JSON schema (`schema.py`). The schema is passed to
llama-cpp-python as a grammar, so every response is valid JSON matching the schema
rather than relying on the model to format it correctly. The same pydantic model
validates the result, so a malformed extraction is caught rather than silently
scored.

The model runs locally from a GGUF file through llama-cpp-python, so the whole
pipeline is free and offline with no API key and no download beyond the quantized
weights you already have. The 4-bit GGUF fits in a 6GB GPU.

Domain rules are encoded in the system prompt and applied consistently in the
ground truth, for example "full colour" maps to CMYK, "mono" maps to Black and
White, leaflets count as flyers, and any folded or bound item is a brochure.

### Evaluation

A held set of synthetic briefs with verified ground truth (`data/ground_truth.json`)
is used to measure field-level accuracy. For each brief the extractor runs and
each predicted field is compared to the gold value:

- Categorical fields (job_type, colour_mode) and numeric fields (quantity, gsm)
  use exact match.
- Free-text fields use a normalised fuzzy match, so trivial wording differences
  do not count as errors while genuine mistakes do.

`evaluate.py` reports per-field accuracy and an overall figure, and writes a
results table you can paste straight into this README.

## Results

Run `python evaluate.py` and paste the generated table from
`results/results_table.md` here.

| Field | Accuracy | Correct / Total |
| --- | --- | --- |
| job_type | _run eval_ | |
| colour_mode | _run eval_ | |
| quantity | _run eval_ | |
| gsm | _run eval_ | |
| product | _run eval_ | |
| size | _run eval_ | |
| paper_stock | _run eval_ | |
| finish | _run eval_ | |
| deadline | _run eval_ | |
| delivery | _run eval_ | |
| contact | _run eval_ | |
| Overall | _run eval_ | |

## Setup

This runs a local GGUF model through llama-cpp-python. No API key, no account, no
cost. It reuses quantized weights you already have (for example a split
qwen2.5-7b-instruct q4_k_m GGUF).

1. Install llama-cpp-python with CUDA support so it uses your GPU. In PowerShell,
   with your virtual environment active:

   ```powershell
   $env:CMAKE_ARGS = "-DGGML_CUDA=on"
   pip install llama-cpp-python
   pip install pydantic gradio pdfplumber
   ```

   If the CUDA build is awkward, a plain `pip install llama-cpp-python` still works
   on the CPU, just slower.

2. Point the pipeline at the FIRST part of your GGUF (the loader picks up the rest
   of a split automatically). The default is already set to a qwen2.5-7b path;
   override it with MODEL_PATH:

   ```powershell
   $env:MODEL_PATH = "C:\Users\e16008577\Downloads\RP72026\LLMPAPER\models\qwen2.5-7b\qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf"
   ```

3. Write the dataset:

   ```powershell
   python make_seed_data.py
   ```

The 4-bit 7B GGUF fits in 6GB of VRAM, so it should run fully on an RTX 4050. If
you ever run out of GPU memory, lower the offload with `$env:N_GPU_LAYERS = "20"`
to split work between GPU and CPU.

## Usage

Extract a single brief:

```bash
python extractor.py "500 business cards, 350gsm silk, matt lam, full colour, by Friday, collect"
python extractor.py path/to/brief.pdf
```

Run the evaluation:

```bash
python evaluate.py
```

Expand the dataset with model-generated briefs:

```bash
python generate_data.py --n 20
```

Launch the Gradio app:

```bash
python app.py
```

## Repository structure

```
print-brief-extractor/
  README.md            this file
  requirements.txt
  schema.py            pydantic output schema, single source of truth
  extractor.py         classify + extract in one tool-forced LLM call
  make_seed_data.py    writes 26 verified synthetic briefs + ground truth
  generate_data.py     LLM generation to expand the dataset
  evaluate.py          field-level accuracy against ground truth
  app.py               Gradio interface
  data/
    briefs/            individual brief text files
    ground_truth.json  gold fields per brief
  results/             predictions and accuracy tables (written by evaluate.py)
```

## CV line

Built an LLM document-understanding pipeline that classifies unstructured print
briefs into four job types and extracts eleven structured order fields, reaching
XX% field-level accuracy on a 26-brief synthetic benchmark, deployed as a Gradio
app (Python, pydantic, a local quantized LLM via llama-cpp-python with grammar
constrained JSON output, pdfplumber).
