"""Evaluate the extractor against the ground truth set.

Runs the extractor over every brief, compares each field to the gold value, and
reports field-level accuracy. Categorical and numeric fields use exact match;
free-text fields use a normalised fuzzy match so trivial wording differences do
not count as errors.

Outputs:
    results/predictions.json     full predicted fields per brief
    results/per_item.csv         per-brief, per-field correctness
    results/results_table.md     summary table to paste into the README

Usage:
    python evaluate.py
"""

from __future__ import annotations

import csv
import json
from difflib import SequenceMatcher
from pathlib import Path

from schema import ALL_FIELDS, CATEGORICAL_FIELDS, NUMERIC_FIELDS
from extractor import extract_brief, load_brief_text

DATA_DIR = Path("data")
RESULTS_DIR = Path("results")
FUZZY_THRESHOLD = 0.82


def _norm(value) -> str:
    if value is None:
        return ""
    return " ".join(str(value).lower().split())


def fields_match(field: str, gold, pred) -> bool:
    """Decide whether a predicted field value matches the gold value."""
    # Both empty counts as a correct null prediction.
    if gold is None and pred is None:
        return True
    if gold is None or pred is None:
        return False

    if field in NUMERIC_FIELDS:
        try:
            return int(gold) == int(pred)
        except (TypeError, ValueError):
            return _norm(gold) == _norm(pred)

    g, p = _norm(gold), _norm(pred)

    if field in CATEGORICAL_FIELDS:
        return g == p

    # Free text: exact, containment, or high fuzzy ratio.
    if g == p:
        return True
    if g in p or p in g:
        return True
    return SequenceMatcher(None, g, p).ratio() >= FUZZY_THRESHOLD


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    ground_truth = json.loads((DATA_DIR / "ground_truth.json").read_text(encoding="utf-8"))

    field_correct = {f: 0 for f in ALL_FIELDS}
    field_total = {f: 0 for f in ALL_FIELDS}
    predictions = []
    per_item_rows = []
    errors = 0

    for item in ground_truth:
        brief_id = item["id"]
        gold = item["fields"]
        text = load_brief_text(DATA_DIR / "briefs" / item["brief_file"])

        try:
            pred_model = extract_brief(text)
            pred = pred_model.model_dump(mode="json")
        except Exception as exc:  # count a failed extraction as all-wrong
            errors += 1
            print(f"[{brief_id}] extraction error: {exc}")
            pred = {f: None for f in ALL_FIELDS}

        predictions.append({"id": brief_id, "fields": pred})

        row = {"id": brief_id}
        for f in ALL_FIELDS:
            ok = fields_match(f, gold.get(f), pred.get(f))
            field_total[f] += 1
            field_correct[f] += int(ok)
            row[f] = int(ok)
        per_item_rows.append(row)
        item_score = sum(row[f] for f in ALL_FIELDS) / len(ALL_FIELDS)
        print(f"[{brief_id}] {item_score:.0%} fields correct")

    # Save raw predictions.
    (RESULTS_DIR / "predictions.json").write_text(
        json.dumps(predictions, indent=2), encoding="utf-8"
    )

    # Save per-item CSV.
    with (RESULTS_DIR / "per_item.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["id"] + ALL_FIELDS)
        writer.writeheader()
        writer.writerows(per_item_rows)

    # Build summary.
    total_correct = sum(field_correct.values())
    total_cells = sum(field_total.values())
    overall = total_correct / total_cells if total_cells else 0.0

    lines = ["| Field | Accuracy | Correct / Total |", "| --- | --- | --- |"]
    for f in ALL_FIELDS:
        acc = field_correct[f] / field_total[f] if field_total[f] else 0.0
        lines.append(f"| {f} | {acc:.0%} | {field_correct[f]} / {field_total[f]} |")
    lines.append(f"| **Overall** | **{overall:.0%}** | **{total_correct} / {total_cells}** |")
    table = "\n".join(lines)

    (RESULTS_DIR / "results_table.md").write_text(table + "\n", encoding="utf-8")

    print("\n" + table)
    print(f"\nOverall field-level accuracy: {overall:.1%}")
    if errors:
        print(f"Extraction errors: {errors}")


if __name__ == "__main__":
    main()
