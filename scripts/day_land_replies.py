"""Verify returned aggregate cells, reproduce the control bands and file TP79."""

import json
from pathlib import Path

import numpy as np
from day_cpu import DAY
from day_reply_pairs_b import contrasts
from day_story_return import REPLY_FILES, REPLY_PLAN, REPLY_SOURCE, read, sha
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append


def inspect():
    transfer = read(DAY / "TP79-directed-transfer.json")
    area = Path(transfer["mirror"])
    if not (
        transfer["nativeExited"]
        and transfer["cpuLeaseReacquired"]
        and transfer["privateDesignCount"] == 601
        and set(transfer["files"]) == REPLY_FILES
        and all(sha(area / k) == v for k, v in transfer["files"].items())
    ):
        raise ValueError("Unverified transfer")
    h = sha(area / "receipt.json")
    rec = read(area / "receipt.json")
    if (
        rec["owner"]["registration"] != REPLY_PLAN
        or rec["result"]["Q33"] != REPLY_SOURCE
        or read(area / "complete.json") != {"sourceReceiptPin": h}
        or not rec["result"]["pairedBuildsAgree"]
    ):
        raise ValueError("Different registration or builds")
    t = read(area / "trained.json")
    controls = read(area / "controls.json")
    census = read(area / "census.json")
    cnt = np.array(t["counts"])
    effects = contrasts(cnt)
    if not np.allclose(effects, t["effects"], rtol=0, atol=1e-12) or not np.all(
        cnt[..., 0].sum((1, 2)) == census["heldEligibleEdges"]
    ):
        raise ValueError("Trained rates or graph census differ")
    nulls = {k: [] for k in controls}
    with (area / "control-counts.jsonl").open(encoding="utf8") as f:
        for i, line in enumerate(f):
            row = json.loads(line)
            if row["ordinal"] != i or set(row["counts"]) != set(nulls):
                raise ValueError("Unregistered null row")
            for k, cells in row["counts"].items():
                c = np.asarray(cells)
                if (
                    c.shape != (2, 3, 2, 2)
                    or np.any(c[..., 1] > c[..., 0])
                    or np.any(c < 0)
                    or not np.all(c[..., 0].sum((1, 2)) == census["heldEligibleEdges"])
                ):
                    raise ValueError("Invalid null counts")
                nulls[k].append(contrasts(c))
    for arm, observations in nulls.items():
        if len(observations) != 200:
            raise ValueError("Incomplete null family")
        v = np.asarray(observations)
        for i, line in enumerate(controls[arm]):
            for j, cell in enumerate(line):
                sample = v[:, i, j]
                sample = sample[np.isfinite(sample)]
                if cell["valid"] != len(sample) or not len(sample):
                    raise ValueError("Missing control draws")
                low, med, high = np.percentile(sample, [2.5, 50, 97.5])
                np.testing.assert_allclose(
                    [low, med, high], cell["band"], atol=1e-12, rtol=0
                )
                point = effects[i, j]
                cell.update(
                    position="above"
                    if point > high
                    else "below"
                    if point < low
                    else "inside",
                    pAtLeast=(1 + int(sum(sample >= point))) / (1 + len(sample)),
                    pAtMost=(1 + int(sum(sample <= point))) / (1 + len(sample)),
                )
    return rec, h, census, t, controls


def main():
    rec, h, census, t, controls = inspect()
    path = PUBLIC / "readers-tp79-directed-2026-11.json"
    ledger = "E-TP79-DIRECTED-20261128"
    limit = "High RAGE is a model score. The archive supplies no human anger or yielding label. Reply links show that a reply was recorded. They do not establish intent."
    verdict = "Returned high-RAGE scores were more frequent after high-RAGE messages at all three ranks. Equal rank did not lead. Messages from below with high RAGE received more replies from their addressee. None of the six differences between ranks cleared both dealt controls."
    for row in range(2):
        for j in range(3, 6):
            a, b = (
                controls[k][row][j]["position"] for k in ("allSpeakers", "editFifths")
            )
            if a == b and a != "inside":
                raise ValueError("Review rank verdict")
    if not (
        min(t["effects"][0][:3]) > 0
        and t["effects"][0][1] > t["effects"][0][2]
        and t["writerDraws"][1][1]["band"][0] > 0
    ):
        raise ValueError("Review observed direction")
    put(
        path,
        {
            "card": "TP79",
            "ledger": ledger,
            "sourceReceiptPin": h,
            "registrationPin": REPLY_PLAN,
            "q33": REPLY_SOURCE,
            "source": "ConvoKit Wikipedia talk pages (CC BY-SA 4.0).",
            "design": rec["result"],
            "census": census,
            "trained": t,
            "controls": controls,
            "verdict": verdict,
            "limit": limit,
        },
    )
    append(
        PUBLIC / "EVIDENCE_LEDGER.jsonl",
        {
            "id": ledger,
            "date": "2026-11-28",
            "family": "Round 37 reader measurements",
            "claims": ["A3", "T1"],
            "question": "Does returned anger depend on the relative administrator rank of the speakers?",
            "data": path.as_posix(),
            "estimate": {
                "eligibleEdges": census["heldEligibleEdges"],
                "returnDifferences": t["effects"][0][:3],
                "answerDifferences": t["effects"][1][:3],
                "sourceReceiptPin": h,
            },
            "interval": "2,000 whole exposure-writer resamples. 200 unrestricted flag deals, 200 edit-stratified flag deals and 200 rotated heads.",
            "bar": "Read rank contrasts against both dealt controls. The registered directional pattern requires equal rank to lead and fewer replies from below.",
            "verdict": verdict,
            "limit": limit,
        },
    )
    print(path, sha(path))


if __name__ == "__main__":
    main()
