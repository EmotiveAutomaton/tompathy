"""File TP85's two registered short sources and their carried TP66 comparisons."""

from day_land_ceilings import verified
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append
from word_table_lane import pin

LIMIT = (
    "Position in these short accounts follows narrative order. The proposed grief sequence concerns weeks or months. "
    "The longer sources require separate loss-window comparisons."
)


def main():
    h, receipt, tables = verified("TP85-short")
    path = PUBLIC / "readers-tp85-short-2026-11.json"
    ledger = "E-TP85-SHORT-20261128"
    put(
        path,
        {
            "card": "TP85-short",
            "ledger": ledger,
            "sourceReceiptPin": h,
            "source": receipt["source"],
            "registrationPin": receipt["registration"],
            "buildAPin": receipt["buildA"],
            "buildBPin": receipt["buildB"],
            "comparisonPin": receipt["comparison"],
            "draws": 2000,
            "tables": tables,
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
            "question": "Does SEEKING come first in the written sequence of a loss?",
            "data": path.as_posix(),
            "estimate": {
                "newSeekingBeforeRage": {
                    s: v["comparisons"]["SEEKING before RAGE"]["difference"]
                    for s, v in tables.items()
                },
                "sourceReceiptPin": h,
            },
            "interval": "2,000 whole-writer resamples, with controls matched on exact sentence count in each source.",
            "bar": "Both pair and earlier first-channel position must clear zero for a full link. Both links required for the chain.",
            "verdict": "Neither short source meets the full chain. RAGE is later on chat and SADNESS is later in recalled events.",
            "limit": LIMIT,
        },
    )
    print(path.as_posix(), pin(path), h)


if __name__ == "__main__":
    main()
