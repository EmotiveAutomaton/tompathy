"""File the original-author component stability portion of TP87."""

from day_group_components import TABLE
from day_land_ceilings import verified
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append


def land():
    h, receipt, tables = verified("TP87-components")
    source = receipt["source"]
    if (
        source["tp70Aggregate"] != TABLE
        or source["authors"] != 5426
        or tables["rotatedFloor"] != 3
    ):
        raise ValueError("Component source or original floor differs")
    counts = {
        k: sum(row["keptForNaming"] for row in rows)
        for k, rows in tables["components"].items()
    }
    limit = "Topics can account for tag correlations across authors. Component names depend on the chosen dimension and rotation."
    ledger = "E-TP87-COMPONENTS-20261128"
    path = PUBLIC / "readers-tp87-components-2026-11.json"
    put(
        path,
        {
            "card": "TP87-components",
            "sourceReceiptPin": h,
            "registrationPin": receipt["registration"],
            "buildAPin": receipt["buildA"],
            "buildBPin": receipt["buildB"],
            "comparisonPin": receipt["comparison"],
            "ledger": ledger,
            "source": source,
            "tables": tables,
            "stableCounts": counts,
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
            "question": "Which tag components recur across the two author halves?",
            "data": path.as_posix(),
            "estimate": {"counts": counts, "sourceReceiptPin": h},
            "interval": "The registered split compares component loadings with Tucker congruence.",
            "bar": "Congruence of at least 0.85 qualifies a component for naming. Salient absolute loading is at least 0.40.",
            "verdict": f"{counts['3']} of three components eligible at the original rotated floor.",
            "limit": limit,
        },
    )
    print(path, h)


def land_links(linear=False):
    from day_group_links import COMPONENT

    card = "TP87-linear-map" if linear else "TP87-links"
    h, receipt, tables = verified(card)
    src = receipt["source"]
    if (
        src["componentReceipt"] != COMPONENT
        or tables["authors"] != 5426
        or tables["draws"] != 2000
        or len(tables["channels"]) != 10
    ):
        raise ValueError("Wrong TP87 association sources or bootstrap")
    ledger = "E-TP87-LINEAR-MAP-20261128" if linear else "E-TP87-LINKS-20261128"
    path = PUBLIC / f"readers-{card.lower()}-2026-11.json"
    extra = {}
    if linear:
        import json

        previous = json.loads((PUBLIC / "readers-tp87-links-2026-11.json").read_bytes())
        if previous["sourceReceiptPin"] != src["originalLinkReceipt"]:
            raise ValueError("Rank-based table source differs")
        changes = {}
        for name, row in tables["channels"].items():
            before = previous["tables"]["channels"][name]["mapGroups"]["highest"]
            after = row["mapGroups"]["highest"]
            changes[name] = {
                "rankBased": before,
                "linear": after,
                "changed": before != after,
            }
        extra["highestComparison"] = changes
    limit = "The channels and tag groups describe readings of the same blog openings. No external trait or need rating is available."
    put(
        path,
        {
            "card": card,
            **extra,
            "sourceReceiptPin": h,
            "registrationPin": receipt["registration"],
            "buildAPin": receipt["buildA"],
            "buildBPin": receipt["buildB"],
            "comparisonPin": receipt["comparison"],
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
            "question": "Which standardized linear map groups correlate most with the ten channel readings?"
            if linear
            else "Which author-level components and groups correlate most with the ten channel readings?",
            "data": path.as_posix(),
            "estimate": {"authors": 5426, "draws": 2000, "sourceReceiptPin": h},
            "interval": "Fraction of whole-author bootstrap samples retaining each highest signed rank correlation.",
            "bar": "Descriptive comparison with no admission threshold.",
            "verdict": "Registered linear map scores filed."
            if linear
            else "Original channel associations filed.",
            "limit": limit,
        },
    )
    print(path, h)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--links", action="store_true")
    parser.add_argument("--linear-map", action="store_true")
    opts = parser.parse_args()
    if opts.links or opts.linear_map:
        land_links(linear=opts.linear_map)
    else:
        land()
