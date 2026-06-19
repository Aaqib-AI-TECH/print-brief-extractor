"""Generate additional synthetic print briefs with ground truth using the local GGUF model.

Expands the seed set. Reuses the same model loaded by extractor.py. Each call asks
the model for a messy brief plus its correct fields, schema-constrained, so brief
and ground truth stay consistent. New items append to data/ground_truth.json.

Usage:
    python generate_data.py --n 20
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from schema import PrintBrief, EXTRACTION_JSON_SCHEMA
from extractor import _load

DATA_DIR = Path("data")
BRIEFS_DIR = DATA_DIR / "briefs"
JOB_TYPES = ["business_cards", "flyers", "brochure", "banner", "other"]

GEN_SYSTEM = (
    "You generate realistic synthetic data for a print shop order extraction system. "
    "Each example is a messy, natural customer brief plus the correct structured fields. "
    "Use UK print conventions. 'Full colour' implies CMYK. Set a field to null only when "
    "the brief genuinely does not state it."
)

GEN_SCHEMA = {
    "type": "object",
    "properties": {
        "brief_text": {"type": "string"},
        "fields": EXTRACTION_JSON_SCHEMA,
    },
    "required": ["brief_text", "fields"],
}


def generate_one(job_type: str) -> dict:
    llm = _load()
    response = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": GEN_SYSTEM},
            {"role": "user", "content": (
                f"Create one synthetic brief whose correct job_type is '{job_type}'. "
                "Vary which optional details are present or missing."
            )},
        ],
        response_format={"type": "json_object", "schema": GEN_SCHEMA},
        temperature=0.8,
        max_tokens=700,
    )
    data = json.loads(response["choices"][0]["message"]["content"])
    validated = PrintBrief.model_validate(data["fields"])
    return {"brief_text": data["brief_text"], "fields": validated.model_dump(mode="json")}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=20, help="How many new briefs to generate.")
    parser.add_argument("--start-index", type=int, default=100)
    args = parser.parse_args()

    BRIEFS_DIR.mkdir(parents=True, exist_ok=True)
    gt_path = DATA_DIR / "ground_truth.json"
    ground_truth = json.loads(gt_path.read_text(encoding="utf-8")) if gt_path.exists() else []

    for i in range(args.n):
        job_type = JOB_TYPES[i % len(JOB_TYPES)]
        try:
            example = generate_one(job_type)
        except Exception as exc:
            print(f"skip {i}: {exc}")
            continue
        brief_id = f"g{args.start_index + i:04d}"
        brief_file = f"{brief_id}.txt"
        (BRIEFS_DIR / brief_file).write_text(example["brief_text"], encoding="utf-8")
        ground_truth.append({"id": brief_id, "brief_file": brief_file, "fields": example["fields"]})
        print(f"generated {brief_id} ({job_type})")

    gt_path.write_text(json.dumps(ground_truth, indent=2), encoding="utf-8")
    print(f"\nTotal briefs now: {len(ground_truth)}")


if __name__ == "__main__":
    main()
