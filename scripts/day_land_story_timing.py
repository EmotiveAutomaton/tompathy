"""File the independently reproduced sentence timing results from recalled narratives."""

from pathlib import Path

from day_cpu import DAY, differences
from day_story_return import SOURCE, STORY_PLANS, TIMING, read, returned_files, sha
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append


def returned(job):
    transfer = read(DAY / (job + "-transfer.json"))
    area = Path(transfer["mirror"])
    receipt = read(area / "receipt.json")
    source = transfer["sourceReceiptPin"]
    if not (
        transfer["nativeExited"] and transfer["cpuLeaseReacquired"]
        and set(transfer["files"]) == returned_files(job)
        and all(sha(area / k) == h for k, h in transfer["files"].items())
        and read(area / "complete.json") == {"sourceReceiptPin": source}
        and source == sha(area / "receipt.json")
        and receipt["result"]["Q30"] == SOURCE
        and receipt["owner"]["registration"] == STORY_PLANS[job]
        and receipt["owner"] == read(area / "released.json")["owner"] == transfer["owner"]
    ):
        raise ValueError("Different source, registration, verified release or transfer")
    a, b = [read(area / f"build-{k}.json") for k in "ab"]
    if differences(a, b):
        raise ValueError("The independent builds disagree")
    return {"card": job, "sourceReceiptPin": source, "Q30": SOURCE, "registrationPin": STORY_PLANS[job],
                "buildAPin": sha(area / "build-a.json"), "buildBPin": sha(area / "build-b.json"),
                "census": read(area / "census.json"), "tables": a}


def land():
    record = returned(TIMING)
    c = record["census"]
    if (c["stories"], c["writers"], sum(c["classes"].values())) != (2779, 2662, 49395):
        raise ValueError("Different registered human roster")
    name = "E-TP65-STORIES-20261129"
    limit = "Reader B supplied the timing labels. These scores describe written accounts. The recalled-story roster has no W timing check, worry readings or independent sentence-level timing labels."
    result = record["tables"]
    change = result["changeMinusNeither"]["outputs"]
    low = sorted(k for k, v in change.items() if v["interval"][-1] < 0 and not v["nearBar"])
    ahead = result["aheadMinusLanded"]["outputs"]
    target = PUBLIC / "readers-tp65-stories-2026-11.json"
    put(target, dict(record, ledger=name, limit=limit))
    append(PUBLIC / "EVIDENCE_LEDGER.jsonl", {
        "id": name, "date": "2026-11-29", "family": "Round 37 reader measurements", "claims": ["A1", "T2", "T3"],
        "question": "Within recalled stories, which channel scores change between sentences anticipating an event and sentences reporting it already happened?",
        "data": target.as_posix(), "estimate": {"clearLowerOnChange": low, "aheadMinusLanded": {k: v["value"] for k, v in ahead.items()}},
        "interval": "2,000 whole-writer resamples, removing story means and adjusting for sentence position.",
        "bar": "Every channel should rise on change sentences. FEAR, SEEKING and LUST should be higher ahead than landed; SADNESS, RAGE and PRIDE lower.",
        "verdict": f"{len(low)} channels were clearly lower on change than on neither. FEAR was higher on landed than ahead, reversing its registered direction.",
        "limit": limit})
    print(target, sha(target))


if __name__ == "__main__":
    land()
