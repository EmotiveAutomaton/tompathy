"""Land TP76 only after both calculations and the complete source inventory agree."""

from pathlib import Path

from day_cpu import DAY
from day_land_story_timing import returned
from day_story_return import OPENNESS, read, sha
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append


def decisions(build):
    bands = build["bands"]
    if set(bands) != {"iso", "rot"} or any(v["sets"] != 1000 for v in bands.values()):
        raise ValueError("Incomplete control family")
    result = {}
    for name in ("curiosity", "SEEKING"):
        row = build["trained"][name]
        if row["validDraws"] != 2000 or row["value"] is None or row["interval"] is None:
            raise ValueError("Incomplete writer comparison")
        band = bands["rot"]
        high = max(band["family95"], band["cell975"])
        near_rot = min(abs(abs(v) - high) for v in row["interval"]) <= row["standardError"]
        result[name] = {
            "positiveInterval": row["interval"][0] > 0,
            "exceedsRotFamily": abs(row["value"]) > band["family95"],
            "exceedsRotCell": abs(row["value"]) > band["cell975"],
            "nearZero": row["nearBar"],
            "nearRotBar": near_rot,
        }
    return result


def land():
    record = returned(OPENNESS)
    transfer = read(DAY / (OPENNESS + "-transfer.json"))
    census = record["census"]
    if not (
        transfer["privateVectorCount"] == census["privateVectorFiles"] == 494
        and transfer["privateManifestPin"] == census["privateManifest"]
        and census["eligible"] + census["conflictingOrInvalidRatings"] == census["writers"] == 2662
        and (census["sentences"], census["stories"]) == (49395, 2779)
    ):
        raise ValueError("Unverified vector inventory or writer count")
    verdicts = decisions(record["tables"])
    if verdicts != decisions(read(Path(transfer["mirror"]) / "build-b.json")):
        raise ValueError("The independent builds classify an estimate differently")
    c = verdicts["curiosity"]
    passed = (c["positiveInterval"] and c["exceedsRotFamily"] and c["exceedsRotCell"]
              and not c["nearZero"] and not c["nearRotBar"])
    verdict = ("Curiosity cleared the registered positive-association checks." if passed else
               "Curiosity did not clear the registered positive-association checks.")
    limit = "Openness is the writer’s released self-rating. The comparison applies to recalled stories. Individual ratings, vectors and narratives stay at source."
    target = PUBLIC / "readers-tp76-openness-2026-11.json"
    key = "E-TP76-OPENNESS-20261129"
    put(target, {**record, "decisions": verdicts, "curiosityPass": passed, "verdict": verdict,
                 "limit": limit, "ledger": key})
    append(PUBLIC / "EVIDENCE_LEDGER.jsonl", {
        "id": key, "date": "2026-11-29", "family": "Round 37 reader measurements", "claims": ["P5", "S3"],
        "question": "Across writers of recalled stories, do curiosity and SEEKING track self-rated openness?",
        "data": target.as_posix(), "estimate": {k: v["value"] for k, v in record["tables"]["trained"].items()},
        "interval": "Two rank calculations on 2,000 whole-writer resamples; 1,000 orientations per control family.",
        "bar": "Curiosity positive with a clear writer interval and both rotated bounds, subject to CX.",
        "verdict": verdict, "limit": limit,
    })
    print(target, sha(target))


if __name__ == "__main__":
    land()
