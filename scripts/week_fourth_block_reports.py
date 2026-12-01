"""Public reports for the six-hour November 30 morning block."""

from week_second_block_reports import PRIVATE, SUPPORT, WAVES, reviewed

FOLDER = "docs/exchange/r39/block-04/"
SOURCE = FOLDER + "closure.json"
PIN = "f0ed72548a4a356fb882121c0b7bce7fb0015f88c2a8505c229a3c425370e083"
STORIES = "Hippocorpus V3, recalled stories only; no dataset licence stated in the held release."
COSO = "CoSoWELL Release 2, older-adult narratives."
SOURCE_NAMES = {
    "ed": "EmpatheticDialogues, CC BY-NC 4.0 (research use).",
    "envent": "Crowd-enVENT, CC BY 4.0.",
    "Q30-change": STORIES,
    "foundational-need-support": SUPPORT,
    "real-world-worry-waves": WAVES,
    "cosowell-release-2": COSO,
}


def reports(store, report):
    if SOURCE not in store.files(FOLDER):
        return
    c = reviewed(store, SOURCE, PIN)

    def make(
        code, question, guess, origin, size, numbers, verdict, headline, limit, paths=()
    ):
        return report(
            "R39-" + code,
            "2026-11-30",
            question,
            guess,
            origin,
            size,
            numbers,
            verdict,
            headline,
            limit,
            PRIVATE,
            [*paths, SOURCE],
        )

    for name, meta in c["cards"].items():
        file = FOLDER + "results/" + name + ".json"
        r = reviewed(store, file, meta["aggregatePin"])["result"]
        if name == "TP94h":
            table = r["tables"]["result"]["pairs"]
            numbers = [
                f"- {label} · correlation {cell['own']:.4f}, 95% writer interval [{cell['own_lo']:.4f}, {cell['own_hi']:.4f}], n = {cell['n']}."
                for label, cell in zip(r["tables"]["order"], table, strict=True)
            ]
            question = "Do readings of the life events agree with the writer’s signed impact rating?"
            guess = "Both correlations clear zero, and reader B’s estimate exceeds .5."
            size = "606 events from 511 writers, 603 usable event-impact ratings."
            headline = "Reader B’s pleasantness less unpleasantness correlated .789 with rated impact. PLAY less SADNESS correlated .540. Both lower limits exceeded zero."
            origin, state = WAVES, "met"
        elif name == "TP92b":
            question = "Do signed need marks distinguish relatedness and competence in the writers’ own ratings?"
            guess = "Both matching balance correlations should clear zero and their own cross rows."
            size = "1,104 writers with one episode each. The readers agreed on both parts of 674 marks."
            headline = "The belonging-relatedness balance comparison cleared for both readers and for their agreements. Competence balance remained undecided in all three."
            numbers = []
            for key, group in r["tables"].items():
                for label, cell, decision in zip(
                    ("belonging/relatedness", "competence/competence"),
                    group["result"]["pairs"],
                    group["verdicts"],
                    strict=True,
                ):
                    numbers.append(
                        f"- {key}, {label} · {cell['own']:.4f} [{cell['own_lo']:.4f}, {cell['own_hi']:.4f}], n = {cell['n']}, {decision['verdict']}."
                    )
            origin, state = SUPPORT, "mixed"
        else:
            question = "How closely does reader-rated pleasantness less unpleasantness track total rated need balance?"
            guess = "Report one rank correlation for reader B and one for reader W."
            size = "1,104 episodes from 1,104 writers."
            headline = "The two correlations were .665 for B and .673 for W."
            numbers = []
            for key, group in r["tables"].items():
                cell = group["pairs"][0]
                numbers.append(
                    f"- Reader {key} · {cell['own']:.4f} [{cell['own_lo']:.4f}, {cell['own_hi']:.4f}], n = {cell['n']}."
                )
            origin, state = SUPPORT, "measured"
        numbers.append("Source receipt SHA-256 " + meta["sourceReceiptPin"] + ".")
        yield make(
            name,
            question,
            guess,
            origin,
            size,
            "\n".join(numbers),
            state,
            headline,
            r["limit"],
            [file],
        )
    for key, job in c["jobs"].items():
        code, source = key.split("-", 1)
        sentences = []
        for arm, v in job["arms"].items():
            sentences.append(
                f"{arm} saved {v['valid']:,} valid of {v['rows']:,} scored, with {v['activeSeconds']:.1f} active seconds on the full arm."
            )
        if code in ("Q42", "G19"):
            sentences.append(
                f"The combined panel includes {job['reused']:,} previously saved pilot answers."
            )
        if key == "G18-cosowell-release-2":
            sentences.append(
                "The resumed portion added 62 responses, 60 valid. The initial 8,770 rows matched their original checksum."
            )
        sentences.append("Source receipt SHA-256 " + job["sourceReceiptPin"] + ".")
        yield make(
            key,
            "What coverage did this registered reader panel achieve?",
            "Score the registered roster with the frozen protocol.",
            SOURCE_NAMES[source],
            f"{job['rows']:,} registered items.",
            " ".join(sentences),
            "complete",
            f"{job['valid']:,} of {job['rows']:,} combined responses were valid.",
            "Coverage counts usable responses. Agreement and scientific interpretation have separate criteria.",
        )
    for key, v in c["transfers"].items():
        _, _, src = key.split("-", 2)
        yield make(
            key,
            "Did the registered workstation results reach the Spark intact?",
            "Match both the source receipt and the ordered responses at the destination.",
            SOURCE_NAMES[src],
            "One completed transfer.",
            f"{len(v['files'])} files verified. Transfer receipt SHA-256 {v['sourceReceiptPin']}.",
            "complete",
            "The destination files matched their source hashes.",
            "Transfer establishes input availability.",
        )
    for key, failure in c["failures"].items():
        name = key.removeprefix("card-")
        yield make(
            name + "-block4-stop",
            "Could the registered CoSoWELL operator read its frozen inputs?",
            "The operator must bind each required original input before measuring a relationship.",
            COSO,
            "118 original frozen batches.",
            f"Worker exit {failure['exit']}. Error log SHA-256 {failure['logPin']}.",
            "stopped",
            "The original batches lack the intermediate need vectors requested at intake.",
            "No scientific estimate was produced. The channel-only comparisons can use the saved ten columns. The rotation comparisons require verified supplemental vectors.",
        )
