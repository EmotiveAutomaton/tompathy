"""Report the author census, file transfer and recalled-story checks from Block 11."""

from r48_reports import table
from week_second_block_reports import PRIVATE, reviewed

FOLDER = "docs/exchange/r39/block-11/"
START = FOLDER + "startup.json"
CLOSURE = FOLDER + "cpu-closure.json"


def reports(store, report):
    if START not in store.files(FOLDER):
        return
    startup = reviewed(store, START, "1a4d11901e678c30275edaafbf322fb0afcafcb2e1639e04fb6d3ef727a0e1b4")
    path = FOLDER + "results/TP105-opening-count.json"
    package = reviewed(store, path, "fa3972ef3ec4ab4de5238c87c59d70b46764cadb21d7fc78223a0b25195fa62e")
    if package["hashes"] != startup["earlyArtifacts"]["TP105-opening-count"]:
        raise ValueError("The Q45 census does not match its worker receipt")
    r = package["result"]
    n = r["counts"]
    yield report("R39-TP105-opening-count", "2026-12-03",
                 "How many authors have at least 100 valid need marks?",
                 "Part (a) requires 300 such authors.", "Blog Authorship Corpus, Q45.",
                 f"{n['authors']:,} authors and {n['openings']:,} openings.",
                 f"{n['valid']:,} valid answers. {n['authorsWith100']:,} authors had at least 100. "
                 f"Of all authors, {n['authorsWith100SignedFourNeedEvents']:,} had at least 100 answers "
                 "marking gain or loss on one of the four specified needs.",
                 "count met", "852 authors cleared the 100-answer minimum against 300 required.",
                 r["limit"], PRIVATE, [path, START, "scripts/w39_opening_count.py"])
    files = startup["workstationUploads"]["G24"]["files"]
    if files != startup["sparkCpu"]["transfers"]["G24"]:
        raise ValueError("G24 receiver hashes differ")
    yield report("R39-upload-G24", "2026-12-03", "Did the G24 handoff preserve both files?",
                 "The two hashes must match on both machines.", "Blog Authorship Corpus, G24.",
                 "30,000 saved reader answers and their completion receipt.",
                 f"Combined rows SHA-256 `{files['rows.jsonl']}`. Completion SHA-256 `{files['done.json']}`.",
                 "verified", "Both receiver files matched the workstation hashes.",
                 "Transfer verifies the saved files. A paired comparison requires its own analysis.",
                 PRIVATE, [START, "scripts/w39_cpu.py"])

    if CLOSURE not in store.files(FOLDER):
        return
    closure = reviewed(store, CLOSURE, "36f290cb8f2e6cd5386cf2648760a48e526adb26da08b8d85a49a92b3c1b70e7")
    for card, pin in closure["aggregatePins"].items():
        path = FOLDER + "results/" + card + ".json"
        pkg = reviewed(store, path, pin)
        r = pkg["result"]
        if pkg["hashes"] != closure["artifacts"][card] or r["card"] != card:
            raise ValueError("Block 11 story aggregate differs from the worker receipt")
        agreed = card == "TP110-TP100-stories-agreed"
        rows = []
        for name, entry in r["tables"].items():
            v = entry["result"]
            primary = (", ".join(f"{k}: {word}" for k, word in entry["primaryDispositions"].items())
                       if agreed else entry["primaryDisposition"])
            rows.append([name, v["n_fit"], v["n_new"], v["n_clusters_new"],
                         v["diff_SEV_NONE"], [v["diff_SEV_NONE_lo"], v["diff_SEV_NONE_hi"]],
                         v["diff_SEV_ONE"], [v["diff_SEV_ONE_lo"], v["diff_SEV_ONE_hi"]],
                         primary, entry["disposition"]])
        numbers = table(["Reader/channel", "Fit chats", "Test sentences", "Test writers",
                         "Several minus none", "95% writer interval", "Several minus one",
                         "95% writer interval", "Original story disposition", "Current disposition"], rows)
        controls = ", ".join(f"{k} {'passed' if ok else 'failed'}" for k, ok in r["control"].items())
        numbers += f"\n\nPositive controls for prediction without needs — {controls}."
        if agreed:
            question = "Does reader agreement change which story channels benefit from several need labels?"
            prediction = ("Compare with both original readers. Require agreement on chat timing, need and "
                          "direction, and on story need and direction. Retain Q30’s story timing.")
            headline = ("Two of ten channels changed against at least one original reader. SADNESS lost the "
                        "several-needs result for both readers, and LUST lost it for B.")
        else:
            question = "Does retaining tag directions change which story channels benefit from several need labels?"
            prediction = "Compare each reader and channel with its original story disposition."
            headline = ("Three of 20 reader/channel results changed. PLAY and SHAME lost the several-needs "
                        "result for B, and LUST gained it for W.")
        source = ("EmpatheticDialogues (CC BY-NC 4.0, research only) and Hippocorpus V3 recalled "
                  "stories. The held story release states no dataset licence.")
        n = r["counts"]["stories"]
        size = (f"{n['sentences']:,} of {n['allSentences']:,} story sentences were marked as changed, "
                f"from {n['writers']:,} writers before reader-specific exclusions. Fit and test counts appear per row.")
        limit = r["limit"] + " SHAME has a story head only. These sensitivity checks preserve the primary results."
        yield report("R39-"+card, "2026-12-03", question, prediction, source, size, numbers,
                     "descriptive", headline, limit, PRIVATE, [path, CLOSURE, "scripts/w39_key_events.py"])

    morning = FOLDER + "morning-review.json"
    if morning not in store.files(FOLDER):
        return
    check = reviewed(store, morning, "281a4dde3e0bcf01d5fa616e197c7a6df047fd049df52216d7ba02fc2fbd07b1")
    g25 = check["G25"]
    arm = g25["receipt"]["arms"]["W-loss_named"]
    if (g25["orderedUnique"], g25["orderedValid"]) != (arm["rows"], arm["valid"]):
        raise ValueError("G25 row totals differ")
    yield report("R39-G25", "2026-12-03", "Did reader W finish the registered blog sentences?",
                 "Use TP101’s selected named-loss wording on the original Q31 order.",
                 "Blog Authorship Corpus.", f"{arm['rows']:,} unique sentences in 10,000 registered openings.",
                 f"{arm['valid']:,} valid answers in {arm['activeSeconds']/3600:.3f} active hours. "
                 f"The first 100 took {g25['first100']['seconds']:.2f} seconds. "
                 f"Ordered ID hash `{g25['orderedIdsPin']}`.",
                 "coverage", "All 82,548 answers were valid in the original order.",
                 "Reader W marked whether a loss was named. Agreement with B awaits Q46.",
                 PRIVATE, [morning, "scripts/w39_gpu.py"])
    g26 = check["G26"]
    if g26["handoff"]["previous"] != g25["dispatcherReleased"]["owner"] or not g25["workerExited"]:
        raise ValueError("G26 handoff predecessor differs")
    yield report("R39-handoff-G26", "2026-12-03", "Did G26 acquire the workstation GPU after G25 released it?",
                 "Require exact predecessor exit and lock release before the successor starts.",
                 "Workstation dispatch and GPU receipts.", "One predecessor and one successor.",
                 f"G25 ended at {g25['unit']['ended']}. G26’s native worker started at {g26['owner']['at']}. "
                 f"At review it had saved {g26['progress']['rows']:,} of {g26['progress']['total']:,} answers "
                 f"({g26['progress']['valid']:,} valid).",
                 "verified", "The original G25 worker exited and the registered G26 worker acquired the GPU.",
                 "This records the handoff. G26 coverage is partial at this check.",
                 PRIVATE, [morning, "scripts/w39_gpu_handoff.py"])
    files = check["uploadG25"]["files"]
    if files != check["spark"]["transfer"] or files != g25["pins"]:
        raise ValueError("G25 receiver hashes differ")
    yield report("R39-upload-G25", "2026-12-03", "Did both G25 files arrive intact on Spark?",
                 "Require matching SHA-256 hashes on the two machines.", "Blog Authorship Corpus, G25.",
                 "82,548 saved answers and one completion receipt.",
                 f"Rows SHA-256 `{files['rows.jsonl']}`. Receipt SHA-256 `{files['done.json']}`.",
                 "verified", "Both files matched at the receiver.",
                 "Transfer verifies file integrity. The two-reader study awaits Q46.", PRIVATE,
                 [morning, "scripts/w39_cpu.py"])

    completion = FOLDER + "g26-completion.json"
    if completion not in store.files(FOLDER):
        return
    g26 = reviewed(store, completion, "1f7ea99d389d39a844c2bb28244c4f73c4cbc9a43b753c90f3c56885f13bdbe4")["G26"]
    counts = g26["sourceCoverage"]
    arm = g26["receipt"]["arms"]["W-need"]
    if (sum(v["rows"] for v in counts.values()), sum(v["valid"] for v in counts.values())) != (
        arm["rows"], arm["valid"]
    ):
        raise ValueError("G26 source counts differ from its completion receipt")
    rows = []
    for source, key in (("GoEmotions comments", "forum"), ("ISEAR sentences", "isear")):
        n = counts[key]
        rows.append([source, n["rows"], n["valid"], n["rows"] - n["valid"]])
    numbers = table(["Registered input", "Total", "Valid", "Invalid"], rows)
    numbers += f"\n\nThe reader took {arm['activeSeconds']/3600:.3f} active hours."
    yield report("R39-G26", "2026-12-03", "How many forum and ISEAR need marks did reader W return?",
                 "Score each registered input once in its original order and retain invalid answers.",
                 "GoEmotions held-out forum comments and ISEAR (noncommercial research).",
                 "11,571 whole comments and 21,247 sentences from 7,666 ISEAR reports.", numbers,
                 "coverage", "Reader W returned 32,803 valid answers across 32,818 inputs.",
                 "Agreement with reader B and the TP110 cross-source comparison await Q47.",
                 PRIVATE, [completion, "scripts/w39_rosters.py", "scripts/w39_gpu.py"])
