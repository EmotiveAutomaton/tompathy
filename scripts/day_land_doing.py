"""Land the registered TP83 estimates after both implementations and the exit witness."""

from day_land_ceilings import verified
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append
from word_table_lane import pin

LIMIT = (
    "Writers rated whole events written to assigned feelings. A reader judged whether standing rose. "
    "Chat uses reader ratings for responsibility as well. Standing is descriptive under CW."
)


def main():
    source, receipt, tables = verified("TP83")
    result = tables["envent"]["outsideFit"]
    data = PUBLIC / "readers-tp83-own-doing-2026-11.json"
    ledger = "E-TP83-20261128"
    put(
        data,
        {
            "card": "TP83",
            "ledger": ledger,
            "sourceReceiptPin": source,
            "registrationPin": receipt["registration"],
            "buildAPin": receipt["buildA"],
            "buildBPin": receipt["buildB"],
            "comparisonPin": receipt["comparison"],
            "source": receipt["source"],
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
            "question": "Does reported own responsibility predict PRIDE after accounting for assigned feeling and standing?",
            "data": data.as_posix(),
            "estimate": {
                "outsideFit": result["estimates"],
                "reports": result["reports"],
                "writers": result["writers"],
                "sourceReceiptPin": source,
            },
            "interval": "Percentile intervals from 2,000 whole-writer draws of the fixed study panels.",
            "bar": "Own-doing interval wholly above zero, or wholly inside ±0.05. Standing remains descriptive.",
            "verdict": "Own responsibility clears zero outside the fit. Its interval exceeds the equivalence margin. "
            "The standing coefficient is also positive descriptively.",
            "limit": LIMIT,
        },
    )
    print(data.as_posix(), pin(data), source)


if __name__ == "__main__":
    main()
