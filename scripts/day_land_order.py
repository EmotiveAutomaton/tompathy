"""File one verified TP85 source arm and its registered position comparisons."""

import argparse

from day_land_ceilings import verified
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append
from word_table_lane import pin

LIMIT = (
    "Position in these short accounts follows narrative order. The proposed grief sequence concerns weeks or months. "
    "The longer sources require separate loss-window comparisons."
)


def main(card="TP85-short", attempt=None):
    if attempt is not None and (card, attempt) != ("TP85-blog", "TP85-blog-confirm"):
        raise ValueError("Unexpected continuation for this arm")
    h, receipt, tables = verified(attempt or card)
    path = PUBLIC / f"readers-{card.lower()}-2026-11.json"
    ledger = f"E-{card.upper()}-20261128"
    limit = LIMIT
    interval = "2,000 whole-writer resamples, with controls matched on exact sentence count in each source."
    verdict = "Neither short source meets the full chain. RAGE is later on chat and SADNESS is later in recalled events."
    if card == "TP85-blog":
        if (
            set(tables) != {"blog"}
            or receipt["source"]["panels"]["blog"]["texts"] != 1054
        ):
            raise ValueError("Unexpected registered Q31 blog panel")
        links = tables["blog"]["links"]
        verdict = (
            f"SEEKING before RAGE: {links['SEEKING before RAGE']}. "
            f"RAGE before SADNESS: {links['RAGE before SADNESS']}. "
            f"Full chain: {links['fullSeekingRageSadnessChain']}."
        )
        interval = (
            "2,000 whole-writer resamples, with controls matched on exact window count."
        )
        limit = "Reader B marked loss from the blog opening. There is no independent W loss label. The positions describe written order, with no measurement of elapsed life time."
    put(
        path,
        {
            "card": card,
            "ledger": ledger,
            "sourceReceiptPin": h,
            "source": receipt["source"],
            "registrationPin": receipt["registration"],
            "buildAPin": receipt["buildA"],
            "buildBPin": receipt["buildB"],
            "comparisonPin": receipt["comparison"],
            "draws": 2000,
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
            "interval": interval,
            "bar": "Both pair and earlier first-channel position must clear zero for a full link. Both links required for the chain.",
            "verdict": verdict,
            "limit": limit,
        },
    )
    print(path.as_posix(), pin(path), h)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--card", choices=("TP85-short", "TP85-blog"), default="TP85-short"
    )
    parser.add_argument("--attempt", choices=("TP85-blog-confirm",))
    args = parser.parse_args()
    main(args.card, args.attempt)
