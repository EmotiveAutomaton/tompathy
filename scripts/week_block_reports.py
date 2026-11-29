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
