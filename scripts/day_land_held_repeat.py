"""Land the two registered Round 38 author comparisons after verified DZ agreement."""

import argparse

from day_land_ceilings import verified
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append


def land(card):
    h, receipt, tables = verified(card)
    src = receipt["source"]
    if card == "TP87-held-tables":
        if (
            src["k"],
            src["authors"],
            src["setsPerFamily"],
            src["groupingDraws"],
            src["channelDraws"],
        ) != (100, 5426, 1000, 100, 2000):
            raise ValueError("Unexpected TP87 held-author inputs")
        item = tables["full"]["groups"]["map"]["rot"]
        question = (
            "Does the map's grouping margin survive holding shared topics constant?"
        )
        estimate = {
            "mapMargin": item["marginAboveBand"],
            "orientationP": item["orientationP"],
            "rotatedComponentFloor": tables["full"]["floors"]["rot"]["count"],
        }
        interval = "The TP70 grouping method uses 100 whole-author draws with paired orientation bands. The channel links use 2,000 whole-author draws."
        gate = "The map statistic must exceed the rotated upper band. An interval crossing zero or close to the boundary leaves the margin unresolved."
        limit = "Removing shared topics cannot remove every topic specific to one writer. Rotations and the chosen dimension affect the component labels."
    else:
        if (src["authors"], tables["setsPerFamily"], tables["writerDraws"]) != (
            5409,
            1000,
            2000,
        ):
            raise ValueError("Unexpected TP90 repeat panel")
        question = "Do the trained channel heads repeat more across dated halves than rotated directions?"
        estimate = tables["readings"]["median"]
        interval = "2,000 whole-author draws preserving each writer's two halves."
        gate = "The point estimate of median channel repeat is compared with the central 95% band of 1,000 jointly rotated head sets."
        limit = "Repeat across two halves of one blog establishes that something persisted. It cannot identify what persisted."
    tag = card.upper()
    ledger = f"E-{tag}-20261128"
    public = PUBLIC / f"readers-{card.lower()}-2026-11.json"
    put(
        public,
        {
            "card": card,
            "sourceReceiptPin": h,
            "registrationPin": receipt["registration"],
            "comparisonPin": receipt["comparison"],
            "buildAPin": receipt["buildA"],
            "buildBPin": receipt["buildB"],
            "ledger": ledger,
            "source": src,
            "tables": tables,
            "limit": limit,
        },
    )
    append(
        PUBLIC / "EVIDENCE_LEDGER.jsonl",
        {
            "id": ledger,
            "date": "2026-11-28",
            "family": "Round 38 reader measurements",
            "claims": ["P2"],
            "question": question,
            "data": public.as_posix(),
            "estimate": {**estimate, "sourceReceiptPin": h},
            "interval": interval,
            "bar": gate,
            "verdict": tables["verdict"],
            "limit": limit,
        },
    )
    print(public, h)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("card", choices=["TP87-held-tables", "TP90"])
    land(parser.parse_args().card)
