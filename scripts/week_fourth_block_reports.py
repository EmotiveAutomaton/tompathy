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

    yield from evening_handover(store, report)


def evening_handover(store, report):
    end_file = FOLDER + "evening-handover.json"
    if end_file not in store.files(FOLDER):
        return
    end = reviewed(store, end_file, "5544a9d1f712d196a09f12b762386a215fa020ad742c9925b37d89b3324674aa")
    for key, row in end["jobs"].items():
        source = key.removeprefix("G19-")
        arm = row["arms"]["W-loss_named"]
        yield report(
            "R39-" + key, "2026-11-30", "How many registered named-loss answers did reader W supply?",
            "Retain every position in the panel and reuse the saved pilot answers.",
            SOURCE_NAMES[source], f"{row['rows']:,} registered items.",
            f"W supplied {arm['valid']:,} valid answers across {arm['rows']:,} new items, with "
            f"{arm['activeSeconds']:.1f} scoring seconds. The combined panel included {row['reused']:,} "
            f"pilot answers. Source receipt SHA-256 {row['sourceReceiptPin']}.",
            "complete", f"{row['valid']:,} of {row['rows']:,} combined answers were valid.",
            "This count establishes coverage. Agreement and scientific prediction require separate comparisons.",
            PRIVATE, [end_file],
        )
    failed = end["failedFiller"]
    yield report(
        "R39-G13r-block4-stop", "2026-11-30", "Could the filler recover the registered blog sentence roster?",
        "Resume after the 52,145 saved answers under the original model, settings and item order.",
        "Blog Authorship Corpus, bound opening sentences.", "82,548 registered sentence positions.",
        f"Worker exit {failed['exit']}. Added {failed['rowsAdded']} rows. "
        f"Error log SHA-256 {failed['logPin']}.", "stopped",
        "The loader tried to read the selection hash from the predecessor receipt. The original Q31 registration holds it.",
        "This was an intake failure before inference. The 52,145 earlier sentence answers remain available.",
        PRIVATE, [end_file],
    )
    startup_file = "docs/exchange/r39/block-05/startup.json"
    if startup_file not in store.files("docs/exchange/r39/block-05/"):
        return
    startup = reviewed(store, startup_file, "23552c5f8604602ab7d2b6e5ebe006f801dfc90fb3830392c420f223822130eb")
    park = startup["sparkPark"]
    yield report(
        "R39-Q45-block4-park", "2026-11-30", "How many blog answers survived the Spark handoff?",
        "Park cooperatively and preserve every complete response.", "Blog Authorship Corpus, bound openings.",
        f"{park['rows']:,} saved answers.", f"{park['valid']:,} valid. Prefix SHA-256 {park['rowsPin']}.",
        "parked", "The original 55,558-row prefix and the new parked prefix both matched after resumption.",
        "Counts describe coverage on the ordered filler roster.", PRIVATE, [startup_file],
    )
