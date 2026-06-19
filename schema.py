"""Structured output schema for the print brief extractor.

The pydantic model below is the single source of truth for what the pipeline
extracts. Its JSON schema is fed straight to the Anthropic API as a tool
input_schema, so the field descriptions here double as model instructions.
"""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class JobType(str, Enum):
    business_cards = "business_cards"
    flyers = "flyers"
    brochure = "brochure"
    banner = "banner"
    other = "other"


class ColourMode(str, Enum):
    cmyk = "CMYK"
    rgb = "RGB"
    pantone = "Pantone"
    black_and_white = "Black and White"
    unknown = "unknown"


class PrintBrief(BaseModel):
    """All fields a print shop needs to triage and quote an order."""

    job_type: JobType = Field(
        description=(
            "The product category. business_cards, flyers (includes leaflets), "
            "brochure (any folded or bound multi page job), banner. Use 'other' "
            "for anything that does not fit, such as posters or stickers."
        )
    )
    product: Optional[str] = Field(
        default=None,
        description="Short free text description of the item, e.g. 'double-sided business cards' or '16-page saddle stitched A4 brochure'.",
    )
    quantity: Optional[int] = Field(
        default=None,
        description="Total number of finished items requested. If multiple sets are described, sum them.",
    )
    size: Optional[str] = Field(
        default=None,
        description="Trim or finished size as stated, e.g. 'A5', '85x55mm', '3m x 1m'. Use 'standard' if the brief only says standard size.",
    )
    paper_stock: Optional[str] = Field(
        default=None,
        description="Material or paper type, e.g. 'silk', 'gloss', 'uncoated', 'PVC', 'vinyl'. Null if not stated.",
    )
    gsm: Optional[int] = Field(
        default=None,
        description="Paper weight in grams per square metre, as an integer. Null if not stated.",
    )
    finish: Optional[str] = Field(
        default=None,
        description="Any finishing, e.g. 'matt lamination', 'spot UV', 'eyelets', 'soft touch lamination'. 'none' only if the brief explicitly says no finish. Null if not mentioned.",
    )
    colour_mode: Optional[ColourMode] = Field(
        default=None,
        description="Colour specification. Map 'full colour' to CMYK. Map 'mono' or 'black only' to 'Black and White'. Use 'Pantone' if a Pantone or spot colour is named. Null if not stated.",
    )
    deadline: Optional[str] = Field(
        default=None,
        description="When the customer needs the job, copied as stated, e.g. 'Friday 27th June', 'asap', 'end of month'. Null if not stated.",
    )
    delivery: Optional[str] = Field(
        default=None,
        description="Fulfilment method, e.g. 'collection', 'courier', 'next-day courier', 'standard delivery'. Null if not stated.",
    )
    contact: Optional[str] = Field(
        default=None,
        description="Best contact detail, preferring an email, otherwise a phone number or name. Null if not stated.",
    )


# Fields grouped by how the evaluator should compare them.
CATEGORICAL_FIELDS = ["job_type", "colour_mode"]
NUMERIC_FIELDS = ["quantity", "gsm"]
TEXT_FIELDS = ["product", "size", "paper_stock", "finish", "deadline", "delivery", "contact"]
ALL_FIELDS = CATEGORICAL_FIELDS + NUMERIC_FIELDS + TEXT_FIELDS


# Flat JSON schema used to constrain the local model's output. It is kept
# deliberately simple (enums inlined, no $ref/$defs) because Ollama turns the
# schema into a grammar, and a flat schema is the most reliable across versions.
# Every field is required so the returned JSON always has all keys; optional
# fields are nullable. "full colour" not stated -> colour_mode "unknown".
EXTRACTION_JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "job_type": {
            "type": "string",
            "enum": ["business_cards", "flyers", "brochure", "banner", "other"],
        },
        "product": {"type": ["string", "null"]},
        "quantity": {"type": ["integer", "null"]},
        "size": {"type": ["string", "null"]},
        "paper_stock": {"type": ["string", "null"]},
        "gsm": {"type": ["integer", "null"]},
        "finish": {"type": ["string", "null"]},
        "colour_mode": {
            "type": "string",
            "enum": ["CMYK", "RGB", "Pantone", "Black and White", "unknown"],
        },
        "deadline": {"type": ["string", "null"]},
        "delivery": {"type": ["string", "null"]},
        "contact": {"type": ["string", "null"]},
    },
    "required": ALL_FIELDS,
}
