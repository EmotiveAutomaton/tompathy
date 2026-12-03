"""Render R39's opening reports from the reviewed aggregate-only table."""

import hashlib
import json

FOLDER = "docs/exchange/r39/block-01/"
SOURCE = FOLDER + "startup-aggregates.json"
PIN = "70becccf61942231f696af2cc94565379aae77b57a5af2d0474a76e20353483a"
STORIES = (
    "Hippocorpus V3, recalled stories. The held release states no dataset licence."
)
HOLDS = {
    "source-foundational-need-support": (
        "Does the pooled need-support table reproduce its registered columns?",
        "Foundational Tests of the Need-Support Model, OSF uxneu, CC0.",
        "The registered inputs are pooled Studies 1a–1c and pooled Studies 2a–2b.",
    ),
    "source-real-world-worry-waves": (
        "Can Worry Waves histories be bound by writer?",
        "Real World Worry Waves, OSF 9b85r, CC BY 4.0.",
        "The registered check expects 1,152 writers with all six texts before language exclusions.",
    ),
    "source-sznycer-pride-shame-si": (
        "Does each registered pride item keep its wording across countries?",
        "Sznycer and colleagues' public supplementary item statistics.",
        "The registration expects 400 published pride rows with 25 repeated items in 16 countries.",
    ),
}


def reports(store, report):
    if SOURCE not in store.files(FOLDER):
        return
    raw = store.read(SOURCE).replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("Unreviewed R39 opening aggregate")
    data = json.loads(raw)

    def make(
        code,
        question,
        prediction,
        source,
        size,
        quantities,
        verdict,
        headline,
        limit,
        held,
        script,
    ):
        return report(
            "R39-" + code,
            "2026-11-29",
            question,
            prediction,
            source,
            size,
            quantities
            + " This is a census or a binding check. Sampling intervals and null bands do not apply.",
            verdict,
            headline,
            limit,
            held,
            [SOURCE, "scripts/" + script, "scripts/week_block_reports.py"],
        )

    q = data["completed"]["Q37s"]
    size = f"{q['stories']:,} stories and {q['sentences']:,} sentences from the original roster of 2,662 writers."
    headline = f"{q['finiteUnique']:,} finite, uniquely keyed readings in {q['batches']} verified batches."
    yield make(
        "Q37s",
        "Did the worry encoder cover the recalled stories and sentences?",
        "Every registered unit should have one finite reading.",
        STORIES,
        size,
        headline
        + f" The first {q['first100']['texts']} units took {q['first100']['seconds']:.3f} seconds, excluding loading. The exact native process exited.",
        "complete",
        headline,
        "The writer comparisons are separate measurements.",
        "Story text, individual readings and identifiers stay private.",
        "w39_frozen.py",
    )
    q = data["completed"]["Q30-change"]
    yield make(
        "marked-Q30-change",
        "How many sentences did B mark as changed?",
        "Selection uses the saved valid change mark.",
        STORIES,
        "49,395 sentences across 2,779 stories from 2,662 writers.",
        f"The private selection contained {q['rows']:,} sentences and matched its transfer manifest.",
        "prepared",
        f"{q['rows']:,} sentences met the selection rule.",
        "The selection depends on reader B. Its repeatability requires an independent reader.",
        "Only the approved machines receive sentence text and opaque keys.",
        "w39_rosters.py",
    )
    c = data["completed"]["cosowell-release-2"]
    k = c["counts"]
    yield make(
        "source-cosowell-release-2",
        "Does the full CoSoWELL narrative census reproduce?",
        "The registration expects 11,775 narratives from 1,506 writers.",
        "CoSoWELL release 2, CC BY-NC-SA 4.0.",
        f"{c['texts']:,} narratives from {c['writers']:,} writers.",
        f"Past {k['past']:,}, yesterday {k['yesterday']:,}, future {k['future']:,} and cookie descriptions {k['cookie']:,}. The derived roster matched the source-card hash.",
        "bound",
        "The narrative and writer counts reproduced.",
        "The survey join and its relationship to narrative readings await TP97.",
        "Narratives, opaque writer keys and row-level outputs stay private.",
        "w39_source.py",
    )
    c = data["completed"]["emotion-need-diary-bwr2a"]
    yield make(
        "source-emotion-need-diary-bwr2a",
        "Can the diary cohort and response codes be bound?",
        "The packet describes 177 eligible participants.",
        "Emotion Need Diary Study, OSF bwr2a, CC BY 4.0.",
        f"{c['writers']} distinct nonempty ID values across {c['fileCount']} files.",
        f"The source card exported {c['texts']} texts. The 177-person analysis cohort remains unreconciled.",
        "waiting",
        "TP93 requires a reconciled cohort and a usable response key.",
        "Counting distinct IDs across files cannot establish the eligible participant count.",
        "Diary answers, identities and free text stay private. The release export key must specify answer direction, range and missing codes.",
        "w39_source.py",
    )
    for code, (question, source, prediction) in HOLDS.items():
        err = data["sourceErrors"][code]
        yield make(
            code,
            question,
            prediction,
            source,
            "The worker produced no eligible roster.",
            f"{err['reason']} The worker exited with code {err['exit']}.",
            "binding fault",
            err["reason"],
            "The source discrepancy prevents an estimate of the registered scientific quantity.",
            "Raw rows and identifiers stay private. The next block can apply the single registered retry after source reconciliation.",
            "w39_source.py",
        )
    yield from closed_first_block(store, report)
    from week_fifth_block_reports import reports as fifth_block
    from week_fourth_block_reports import reports as fourth_block
    from week_second_block_reports import reports as second_block
    from week_third_block_reports import reports as third_block

    yield from second_block(store, report)
    yield from third_block(store, report)
    yield from fourth_block(store, report)
    yield from fifth_block(store, report)
    from week_sixth_block_reports import reports as sixth_block

    yield from sixth_block(store, report)
    from week_seventh_block_reports import reports as seventh_block

    yield from seventh_block(store, report)
    from week_eighth_block_reports import reports as eighth_block

    yield from eighth_block(store, report)
    from week_ninth_block_reports import reports as ninth_block

    yield from ninth_block(store, report)
    from week_tenth_block_reports import reports as tenth_block

    yield from tenth_block(store, report)
    from week_eleventh_block_reports import reports as eleventh_block

    yield from eleventh_block(store, report)
    path = "docs/exchange/r39/block-08/startup.json"
    if path in store.files("docs/exchange/r39/block-08/"):
        from week_second_block_reports import PRIVATE, reviewed

        proof = reviewed(store, path, "d1cdbbadd1e0a1b2273ba5aba771da744111733f5dacb30a44d54b4aad01d72f")
        q45 = proof["q45"]
        rows, valid = q45["arm"]["rows"], q45["arm"]["valid"]
        yield report(
            "R39-Q45-complete", "2026-12-01", "Did reader B finish scoring the registered blog openings?",
            "Check every saved position against the registered opening roster and count valid answers.",
            "Blog Authorship Corpus, date-ordered opening roster.",
            f"{rows:,} openings from {q45['writers']:,} writers.",
            f"{valid:,} valid answers and {rows-valid:,} invalid answers. "
            "All positions and saved values matched the registered order and combined output.",
            "completed", "Reader B covered the full roster.",
            "These counts establish coverage. Agreement with reader W requires the paired study.",
            PRIVATE, [path, "scripts/w39_gpu.py"],
        )


def closed_first_block(store, report):
    source = FOLDER + "closure.json"
    if source not in store.files(FOLDER):
        return
    raw = store.read(source).replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != "0c97ec4b4c9cd40c8a91863e4f75147036155223ce7c60a55fb78d4ae0545b30":
        raise ValueError("Block 1 closure differs from the verified receipts")
    record = json.loads(raw)
    event = "Crowd-enVENT, CC BY 4.0."
    texts = "6,600 events from 2,379 writers."
    cards = {
        "TP95": ("Which event appraisals do both readers recover?", "Pleasantness and own responsibility should lead suddenness and social norms.", event, texts, "met",
                 "Pleasantness correlations were .7652 [.7507, .7790] for B and .7344 [.7188, .7486] for W. Own responsibility reached .6143 [.5968, .6304] and .6037 [.5862, .6197]. Both readers cleared all four ordered interval comparisons. Six fields met the settings eligibility rule.", "w39_event.py"),
        "TP103a": ("Do bad feelings last longer at equal reported intensity?", "The curator predicted longer duration for bad feelings. Sadness was predicted to rank highest.", event, texts, "undecided",
                   "The intensity-adjusted bad-minus-good difference was 15.41 duration-rank positions [−70.18, 109.24]. Sadness had the highest mean duration rank, 4,585.47.", "w39_event.py"),
        "TP104a": ("How do readings of recalled stories relate to their writers’ ratings?", "FEAR and worry should track reported stress. SADNESS should track return frequency.", STORIES, "2,779 recalled stories from 2,662 writers.", "mixed",
                   "FEAR correlated .1926 [.1553, .2283] with stress, above its rotated upper bound of .1630. Worry correlated .2211 [.1838, .2567]. The scalar has no rotated band. SADNESS and return frequency correlated .0053 [−.0309, .0429].", "w39_story.py"),
        "TP104b": ("Does the named surprising moment carry a change in the story?", "The reader should mark change more often there, and the sum of the channel readings should be higher.", STORIES, "1,591 matched stories from 1,553 writers, covering 28,138 sentences. The match rule excluded 1,188 stories and resolved 307 tied best matches by first occurrence.", "met",
                   "At the matched sentence, the adjusted change-mark rate rose .1598 [.1376, .1832] and the summed channel reading rose .1824 [.0376, .3293].", "w39_cards.py"),
        "TP104c": ("Do older recalled events read fainter across reported stress groups?", "Older events were predicted to read fainter. Group differences are descriptive.", STORIES, "2,507 stories from 2,414 writers supplied usable ratings. The higher-stress group had 661 stories and the remainder had 1,846.", "descriptive",
                   "The high-stress-minus-remainder differences in the elapsed-time correlations, holding importance and story length fixed, were .0090 [−.0816, .0978] for the sum, .0497 [−.0398, .1338] for SADNESS and −.0162 [−.1000, .0733] for PLAY. All three intervals include zero.", "w39_age.py"),
    }
    held = "Only aggregate results are released. Individual responses, texts and writer keys remain private."
    for key, (question, prediction, origin, size, verdict, headline, script) in cards.items():
        meta = record["cards"][key]
        path = FOLDER + "results/" + meta["file"]
        raw = store.read(path).replace(b"\r\n", b"\n")
        if hashlib.sha256(raw).hexdigest() != meta["filePin"]:
            raise ValueError("Released aggregate differs for " + key)
        data = json.loads(raw)
        quantities = headline + "\n\nThe linked aggregate contains every registered cell, interval, control and available comparison band. Intervals use 2,000 whole-writer resamples. The source receipt SHA-256 is `" + meta["sourceReceiptPin"] + "`."
        yield report("R39-" + key, "2026-11-29", question, prediction, origin, size, quantities,
                     verdict, headline, data["result"]["limit"], held, [path, source, "scripts/" + script])
    for key in ("Q38", "G17", "Q43", "G20", "Q37/cosowell-release-2", "Q39/cosowell-release-2", "G18-prefix", "Q45"):
        job = record["jobs"][key]
        if key in ("Q38", "G17"):
            origin, size = "Q36's registered chat and recalled-event panel.", "1,000 chat texts and 500 recalled events."
        elif key in ("Q43", "G20"):
            origin, size = STORIES, "25,910 sentences selected by Q30."
        elif key == "Q45":
            origin, size = "Blog Authorship Corpus, registered author order and opening prefix.", "8,856 saved openings."
        else:
            origin, size = "CoSoWELL release 2, CC BY-NC-SA 4.0.", "11,775 narratives in the frozen job or 8,832 eligible past, yesterday and future narratives in the marking job."
        if "arms" in job:
            counts = [f"{arm} returned {v['valid']:,} valid of {v['rows']:,} in {v['activeSeconds']:.1f} active seconds." for arm, v in job["arms"].items()]
        elif "batches" in job:
            counts = [f"{job['rows']:,} narratives in {job['batches']} verified batches."]
        elif key == "Q45":
            counts = ["All 8,856 saved marks were valid at the cooperative handoff."]
        else:
            counts = ["G18 preserved 8,770 responses, including 8,710 valid, before releasing the workstation GPU."]
        verdict = "parked" if key in ("G18-prefix", "Q45") else "completed"
        yield report("R39-" + key.replace("/", "-"), "2026-11-29", "What coverage did " + key + " deliver?",
                     "Coverage is counted on the registered roster.", origin, size, " ".join(counts),
                     verdict, counts[0], "Validity counts measure usable responses. Agreement and scientific prediction have separate checks.",
                     held, [source, "scripts/w39_frozen.py" if key.startswith("Q37") else "scripts/w39_gpu.py"])
    yield report("R39-TP99-embedding", "2026-11-29", "Could reader B embed the registered definitions?",
                 "The primary head comparison requires embeddings from reader B.", "Registered label definitions.", "29 definitions planned.",
                 "The registered embedding endpoint returned HTTP 501. Zero usable definition matrices were produced.", "blocked",
                 "The primary comparison has no estimate.", "A different encoder would change the registered measurement.",
                 "No definition embeddings or similarity estimates were released.", [source, "scripts/w39_meaning.py"])
