"""File TP81 from its released, independently checked aggregate calculations."""

from day_cpu import DAY, differences
from rapid_cpu_dispatch import confirmed
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append
from word_table_lane import pin, read

LIMIT = (
    "The estimates describe agreement across a writer's few assigned-feeling reports. "
    "The inventory has two items per trait."
)


def verified(card):
    out = DAY / (card + "-a")
    receipt_pin = confirmed(out)
    receipt = read(out / "receipt.json")
    plan = DAY / (card + "-plan.json")
    if (
        receipt["card"] != card
        or pin(plan) != receipt["registration"]
        or receipt_pin != read(DAY / (card + "-admission/complete.json"))["receiptPin"]
        or read(out / "input.json") != receipt["source"]
    ):
        raise ValueError(f"{card} release, source or registration differs")
    for field, file in (
        ("buildA", "build-a"),
        ("buildB", "build-b"),
        ("comparison", "comparison"),
    ):
        if pin(out / (file + ".json")) != receipt[field]:
            raise ValueError(f"Changed {card} aggregate: " + file)
    first, second = (read(out / name) for name in ("build-a.json", "build-b.json"))
    if read(out / "comparison.json") != {
        "tolerance": 0.001,
        "differences": [],
    } or differences(first, second):
        raise ValueError("Independent calculations disagree")
    return receipt_pin, receipt, first


def land():
    receipt_pin, receipt, first = verified("TP81")
    n = len(first["outputs"]) * len(first["traits"])
    low = first["grids"]["items"]["belowPointTwo"]
    excluded = first["grids"]["items"]["nullStands"]
    public = PUBLIC / "readers-tp81-ceilings-2026-11.json"
    ledger = "E-TP81-20261128"
    put(
        public,
        {
            "card": "TP81",
            "ledger": ledger,
            "sourceReceiptPin": receipt_pin,
            "registrationPin": receipt["registration"],
            "source": receipt["source"],
            "buildAPin": receipt["buildA"],
            "buildBPin": receipt["buildB"],
            "comparisonPin": receipt["comparison"],
            "tolerance": 0.001,
            "draws": 2000,
            "splits": 50,
            "rotatedSets": 200,
            "tables": first,
            "limit": LIMIT,
        },
    )
    append(
        PUBLIC / "EVIDENCE_LEDGER.jsonl",
        {
            "id": ledger,
            "date": "2026-11-28",
            "family": "Round 38 reader measurements",
            "claims": ["P5", "S3"],
            "question": "How much can measurement noise hide in TP63's trait comparisons?",
            "data": public.as_posix(),
            "estimate": {
                "lowCeilings": low,
                "cells": n,
                "boundsBelowPointThree": excluded,
                "sourceReceiptPin": receipt_pin,
            },
            "interval": "Per-output percentile intervals use 2,000 whole-writer draws. The aggregate gives all 145 cell bounds.",
            "bar": "At least 73 (thread) or more than 100 (analyst) item-based ceilings below 0.20.",
            "verdict": f"{low} of {n} ceilings below 0.20. Thread {first['thread']}. Analyst {first['analyst']}.",
            "limit": LIMIT,
        },
    )
    print(public.as_posix(), pin(public), receipt_pin)


if __name__ == "__main__":
    land()
