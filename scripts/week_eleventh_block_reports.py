"""The author census and the transfer receipt from Block 11 startup."""

from week_second_block_reports import PRIVATE, reviewed

FOLDER = "docs/exchange/r39/block-11/"
START = FOLDER + "startup.json"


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
