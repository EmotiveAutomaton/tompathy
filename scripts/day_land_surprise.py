"""File TP86's checked short-source profiles and held-out discrimination."""

from day_land_ceilings import verified
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append
from word_table_lane import pin

LIMIT = (
    "Reader B assesses suddenness from the same words the channels read. Chat surprise is often pleasant. "
    "None of the channel heads was trained on a surprise label."
)


def land():
    source, receipt, panels = verified("TP86-independent")
    if receipt["source"]["intakeReceiptPin"] != verified("TP86-inputs-b")[0]:
        raise ValueError("Source preparation differs")
    file = PUBLIC / "readers-tp86-surprise-2026-11.json"
    ledger = "E-TP86-20261128"
    put(
        file,
        {
            "card": "TP86",
            "ledger": ledger,
            "sourceReceiptPin": source,
            "registrationPin": receipt["registration"],
            "source": receipt["source"],
            "draws": 2000,
            "buildAPin": receipt["buildA"],
            "buildBPin": receipt["buildB"],
            "comparisonPin": receipt["comparison"],
            "tables": panels,
            "limit": LIMIT,
        },
    )
    verdict = (
        ". ".join(
            f"{name}: nearest-word positive {panel['nearestPositive']}, later SEEKING {panel['laterPosition']}"
            for name, panel in panels.items()
        )
        + "."
    )
    append(
        PUBLIC / "EVIDENCE_LEDGER.jsonl",
        {
            "id": ledger,
            "date": "2026-11-28",
            "family": "Round 38 reader measurements",
            "claims": ["P5", "S3"],
            "question": "Is SEEKING elevated or later in reports assigned surprise?",
            "data": file.as_posix(),
            "estimate": {
                "nearest": {s: t["nearest"] for s, t in panels.items()},
                "sourceReceiptPin": source,
            },
            "interval": "2,000 whole-writer resamples per source. Discrimination uses fixed predictions from five writer-disjoint folds.",
            "bar": "Positive nearest-word SEEKING interval and positive SEEKING position interval are separate tests. AUC is descriptive.",
            "verdict": verdict,
            "limit": LIMIT,
        },
    )
    print(file.as_posix(), pin(file), source)


if __name__ == "__main__":
    land()
