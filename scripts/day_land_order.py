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


def stories():
    from pathlib import Path

    from day_cpu import DAY, differences
    from day_story_return import FILES, PLAN, SOURCE, read, sha

    audit = read(DAY / "TP85-stories-transfer.json")
    area = Path(audit["mirror"])
    if (
        not audit["nativeExited"]
        or not audit["cpuLeaseReacquired"]
        or set(audit["files"]) != FILES
        or any(sha(area / k) != h for k, h in audit["files"].items())
    ):
        raise ValueError("Story transfer differs")
    h = sha(area / "receipt.json")
    rec = read(area / "receipt.json")
    if (
        rec["result"]["Q30"] != SOURCE
        or rec["owner"]["registration"] != PLAN
        or audit["sourceReceiptPin"] != h
        or read(area / "complete.json") != {"sourceReceiptPin": h}
    ):
        raise ValueError("Different registered story result")
    a, b = (read(area / k) for k in ("build-a.json", "build-b.json"))
    diff = differences(a, b)
    if diff:
        raise ValueError("Story builds disagree: " + ", ".join(diff))
    census = read(area / "census.json")
    ledger = "E-TP85-STORIES-20261128"
    path = PUBLIC / "readers-tp85-stories-2026-11.json"
    limit = "Reader B assigned loss from the narrative. Positions in the writing do not measure the order of the writer’s emotions during the original experience."
    links = a["links"]
    put(
        path,
        {
            "card": "TP85-stories",
            "ledger": ledger,
            "sourceReceiptPin": h,
            "Q30": SOURCE,
            "registrationPin": PLAN,
            "buildAPin": audit["files"]["build-a.json"],
            "buildBPin": audit["files"]["build-b.json"],
            "census": census,
            "writers": rec["result"]["writers"],
            "sentences": rec["result"]["scores"],
            "stories": rec["result"]["stories"],
            "draws": 2000,
            "tables": a,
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
                "seekingBeforeRage": a["comparisons"]["SEEKING before RAGE"][
                    "difference"
                ],
                "rageBeforeSadness": a["comparisons"]["RAGE before SADNESS"][
                    "difference"
                ],
                "sourceReceiptPin": h,
            },
            "interval": "2,000 whole-writer resamples, matching on exact sentence count. Report the number of estimable draws.",
            "bar": "Both the pair and the earlier first centre must clear zero on each link.",
            "verdict": f"SEEKING before RAGE: {links['SEEKING before RAGE']}. RAGE before SADNESS: {links['RAGE before SADNESS']}. Full chain: {links['fullSeekingRageSadnessChain']}.",
            "limit": limit,
        },
    )
    print(path.as_posix(), pin(path), h)


def main(card="TP85-short", attempt=None):
    if card == "TP85-stories" and attempt is None:
        return stories()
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
        "--card",
        choices=("TP85-short", "TP85-blog", "TP85-stories"),
        default="TP85-short",
    )
    parser.add_argument("--attempt", choices=("TP85-blog-confirm",))
    args = parser.parse_args()
    main(args.card, args.attempt)
