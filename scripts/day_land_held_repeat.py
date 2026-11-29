"""Land registered Round 38 comparisons after verifying both independent builds."""

import argparse

from day_land_ceilings import verified
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append


def land(card, resumed=False):
    h, receipt, tables = verified(card + "-resume" if resumed else card)
    src = receipt["source"]
    verdict = tables.get("verdict")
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
    elif card == "TP90":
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
    elif card == "TP84-tag":
        if (src["panels"]["ed"]["reports"], src["panels"]["envent"]["reports"]) != (
            3153,
            550,
        ) or set(tables) != {"ed", "envent"}:
            raise ValueError("The assigned-loss word panels differ")
        question = "Does the residual SADNESS reading differ by the tag group leading an assigned-loss report?"
        estimate = {
            k: v["outcomes"]["perpendicular"]["groups"]["N3"] for k, v in tables.items()
        }
        interval = "2,000 whole-writer draws. Mixed reports contribute to word sizes and scale and are set aside in the group contrasts."
        gate = "Only chat can carry a verdict, with this tag form contingent on the independent reader-mark agreement rule."
        verdict = "Tag-form comparison filed; final chat interpretation depends on the registered reader-mark route."
        limit = "Losses involving people may resemble the SADNESS head’s training situations. Writer-rated intensity is a separate retrospective measure."
    elif card == "TP82-blog":
        from rapid_content import Q21
        from rapid_head_check import Q20
        from rapid_worry_repeat import ROSTER

        if (
            src["q20"],
            src["q21"],
            src["roster"],
            src["authors"],
            src["occurrences"],
            src["draws"],
            len(tables),
        ) != (Q20, Q21, ROSTER, 5426, 372842, 2000, 63):
            raise ValueError("Different blog source or table coverage")
        question = "How do the six need-group readings vary with channel outputs within a blog writer?"
        estimate = {"savingsDifference": tables["savings/difference"], "authors": 5426}
        interval = "95% percentile intervals from 2,000 whole-writer draws."
        gate = "The packet registers the plain blog cells as descriptions."
        verdict = "Descriptive"
        limit = "Both sets of readings are produced from the same openings. Their association does not validate an independently reported need."
    elif card == "TP82-short-tags":
        from day_keys_inputs import TP83

        if (src["rosterReceipt"], src["sets"], src["writerDraws"]) != (
            TP83,
            1000,
            2000,
        ):
            raise ValueError("Different TP82 roster or control counts")
        expected = {"ed": (24850, 810, 10), "envent": (6600, 2379, 9)}
        if set(tables) != set(expected):
            raise ValueError("Unexpected TP82 source panels")
        for panel, (rows, writers, channels) in expected.items():
            info = src["panels"][panel]
            if (
                info["rows"],
                info["writers"],
                len(info["channels"]),
                len(tables[panel]),
            ) != (rows, writers, channels, 16 * channels + 3):
                raise ValueError("Unexpected TP82 panel coverage")
        question = "How do plain and tag-span-removed channel readings correlate with the need tags within assigned feelings?"
        estimate = {key: tables[key]["savings/difference"] for key in expected}
        interval = "2,000 whole-writer draws per panel. Both control families contain 1,000 sets."
        gate = "Descriptive cells and paired savings contrast. Reader marks carry the registered need verdicts."
        verdict = "Descriptive"
        limit = "The channel and tag heads share report vectors. These correlations cannot establish which need a text describes. SHAME is constant in recalled events."
    else:
        raise ValueError("Unknown card")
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
            "verdict": verdict,
            "limit": limit,
        },
    )
    print(public, h)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "card",
        choices=[
            "TP87-held-tables",
            "TP90",
            "TP82-short-tags",
            "TP82-blog",
            "TP84-tag",
        ],
    )
    parser.add_argument("--resumed", action="store_true")
    args = parser.parse_args()
    land(args.card, args.resumed)
