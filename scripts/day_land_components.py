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


if __name__ == "__main__":
    land()
