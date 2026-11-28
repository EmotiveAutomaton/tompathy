"""File the released TP80 or TP88 agreement aggregate after its independent verification."""

import argparse

from day_land_ceilings import verified
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append


def land(card, attempt=None):
    if attempt not in (None, card, card + "-confirm"):
        raise ValueError("Attempt belongs to a different registered card")
    h, receipt, tables = verified(attempt or card)
    if card == "TP80":
        key = "readers-tp80-topic"
        source = receipt["source"]
        row = tables["settings"]["100"]
        if (
            source["sparkReceipt"]
            != "088fe4bf748bc79c1ba1ca3572a56d5056636431196047716f7b9ebcbbfa606d"
            or set(tables["settings"]) != {"30", "100", "300"}
            or tables["rotations"] != 1000
        ):
            raise ValueError("Different TP80 preparation, settings or rotation count")
        estimate = {
            "survivorSlope": row["survivorSlope"],
            "medianRepeat": row["trainedMedian"],
            "rotatedBand": row["rotatedBand"],
            "fractionOfRawLead": row["fractionOfRawLead"],
        }
        question = "How much of the tag repeat survives subtracting topics shared across writers?"
        bar = "Only K=100 carries the verdict. A survivor slope of at least 0.90 permits interpreting its rotated band."
        verdict = row["verdict"]
        interval = "Central 95% of 1,000 registered rotations. Highest-group estimates also use 2,000 author resamples."
        limit = "Topics specific to a single writer cannot be separated from the writer. The planted check tests a constant offset. No outside score is used."
    else:
        from day_need_pairs import PINS

        key = "readers-tp88-need-agreement"
        source = receipt["source"]
        if source["jobs"] != PINS or tables["combined"]["B-C"]["selected"] != 1500:
            raise ValueError("Wrong need-mark sources or selected panel")
        pair = tables["combined"]["B-C"]
        estimate = {k: pair[k]["kappa"] for k in ("need", "change")}
        question = (
            "How often do independent readers agree on the need and its direction?"
        )
        bar = "Each pooled B/C field is usable at kappa >=0.60, descriptive at 0.40 to below 0.60, and unused below 0.40 until B/W is available."
        verdict = f"Need {pair['need']['tier']}; change {pair['change']['tier']}."
        interval = "Nominal Cohen kappa with 2,000 whole-writer resamples on jointly valid reports."
        limit = "The readers interpret the same words. Agreement is not a rating by the writer."
    f = PUBLIC / (key + "-2026-11.json")
    ledger = "E-" + card.upper() + "-20261128"
    put(
        f,
        {
            "card": card,
            "ledger": ledger,
            "sourceReceiptPin": h,
            "registrationPin": receipt["registration"],
            "source": source,
            "buildAPin": receipt["buildA"],
            "buildBPin": receipt["buildB"],
            "comparisonPin": receipt["comparison"],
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
            "claims": ["P2", "P3", "P5"] if card == "TP80" else ["T2", "T11"],
            "question": question,
            "data": f.as_posix(),
            "estimate": dict(estimate, sourceReceiptPin=h),
            "interval": interval,
            "bar": bar,
            "verdict": verdict,
            "limit": limit,
        },
    )
    print(f, h)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("card", choices=("TP80", "TP88-agreement"))
    parser.add_argument("--attempt")
    args = parser.parse_args()
    land(args.card, args.attempt)
