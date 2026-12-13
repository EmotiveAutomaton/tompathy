"""Bind the original green rows and their registered quantities before any TP181 refit."""

import csv
import json
import re
from collections import Counter
from datetime import date

import word_table_lane as lane
from rapid_gpu import require_pin

TABLE = "RESULTS_TABLE_2026-12-12.csv"
TABLE_PIN = "cb2d05daf553db0cc94afbfde41ef24f588123403814a6770dabc0c0bcd363a3"
REGISTRY = "TP181-sources.json"
REGISTRY_PIN = "6d632ef97476558c211408419087160f417e7552fa6875aed2090cbcb59040c2"

# The quantity is the green part of the original study. A row can include other
# results, including misses. A matrix or a group contrast has no implicit target.
QUANTITIES = {
    "E-attention-row1": ("C", "Word surprisal and a recorded pause. Keep the original missed AUC improvement bar."),
    "E-TP10-features": ("A", "Text forecasts of eight human appraisal ratings. Preserve original held-out reports."),
    "E-TP16": ("A", "Reported worry among 2,500 writers in the original UK sample."),
    "E-TP26": ("A", "Independently labelled worry groups in three corpora. Theme-free scores are descriptive."),
    "E-TP23-fine": ("A", "Twin feeling labels scored by two alternative readers. Preserve each original AUC and its paired comparison."),
    "R40-TP129-partner": ("A", "A partner's rating of liking on the original dialogue roles."),
    "R40-TP121": ("A", "Held-out competence ratings and the separately registered event transfers."),
    "R40-TP118-support": ("A", "Held-out competence and relatedness ratings. Keep own and cross-need comparisons."),
    "R40-TP117-waves": ("A", "Writer-level topic forecasts of 21 worry and concern ratings."),
    "R39-TP102c-events": ("prior contrast", "Named-loss contrasts within high-anxiety event writers."),
    "R39-TP102c-chat": ("prior contrast", "Named-loss contrasts within situations assigned the anxious label."),
    "R39-TP97b": ("prior contrast", "Future versus past prompts within the same session."),
    "R39-TP97a": ("A", "Social readings against contact, network size and loneliness."),
    "R39-TP94h": ("A", "Appraisal and channel readings against the writer's event-impact score."),
    "R39-TP94b": ("A", "Within-writer changes in four readings and their paired feeling ratings."),
    "R39-TP94a": ("A", "Between-person reading and feeling-rating pairs over three waves."),
    "R39-TP95": ("A", "The two readers against the writer's own pleasantness and responsibility ratings."),
    "R39-TP92c": ("group contrast", "Assigned promotion versus prevention prompts. Preserve the difference in SEEKING minus FEAR."),
    "R39-TP104b": ("sentence contrast", "Change at the writer's named surprise sentence versus matched positions."),
    "TP90": ("A", "Channel scores from one date half against the other. Retain the original repeat statistic and direction band."),
    "TP88-discrimination": ("A", "Independent need marks within an assigned word. Keep source and need-specific eligibility."),
    "TP87-held-tables": ("group geometry", "Grouping margin in a topic-adjusted tag correlation matrix against its rotated band."),
    "TP83": ("A", "PRIDE, reported responsibility and reader-marked standing. Retain original slope orientation and controls."),
    "TP70": ("group geometry", "Prespecified groupings in two tag correlation matrices. There is no outcome external to either matrix."),
    "TP68": ("A", "Assigned feeling discrimination. Preserve the pair ranking and dedicated-head AUC comparison."),
    "TP66": ("sentence contrast", "Centre and order of readings within a loss against the registered controls."),
    "TP65": ("sentence contrast", "Within-report changes on sentences marked ahead or landed. Keep sources and directions separate."),
    "TP62": ("label discrimination", "Assigned word and writer identification. Preserve the multiclass and candidate-set metrics."),
    "TP54": ("A", "Registered control slope for sadness and fear. Preserve the original orientation and fear equivalence band."),
    "TP44": ("A", "Reader pleasantness against the event writer's rating in ISEAR."),
    "TP34-word-lifts": ("group contrast", "Signed channel lifts and ranks for assigned words. Preserve the paired word contrasts."),
    "TP35-suddenness": ("A", "Reported suddenness and anger. Preserve the registered within-word slope."),
    "TP39": ("A", "Tag scores across disjoint halves of the same writer's texts. The identification gain is a separate endpoint."),
    "TP43-all": ("A+B", "Date-half repeat and incremental identification. Evaluate each in its registered units."),
    "TP48": ("A", "Assigned proud versus joyful and excited. Keep both held-out AUC comparisons."),
    "TP50": ("group contrast", "Tag and channel loudness for assigned standing words. Keep the tag-minus-channel contrast."),
    "TP51": ("A", "Within and between writer reading-to-reading associations on chat. The blog arm contributed zero complete authors."),
    "TP52": ("A", "Opening worry and the first-person fraction in a disjoint suffix."),
    "TP55": ("profile contrast", "Two differences between assigned-word profiles. Both original positive-direction predictions missed."),
    "R41-TP136-needs-long": ("A", "Forecasts of later reader marks against stranger and dated-community baselines."),
    "R41-TP151-own": ("C", "Actual uptake of offered suggestions. Retain the crowd and matched stranger forecasts."),
    "R42-TP163-TP97a": ("A", "Social readings against contact, network size and loneliness."),
    "R42-TP163-TP94a": ("A", "Emotion readings against the writer's ratings across waves."),
    "R42-TP160-talk-early": ("A+B", "Forecast of administrator status and added skill beside the meter. The full-message arm is pending."),
    "R42-TP160-negotiation": ("A+B", "Forecasts of liking and satisfaction and their added skill."),
    "R42-TP162-fit-20000": ("C", "Recorded human votes with the registered matched-length check."),
    "R42-TP161-writer": ("B", "Added held-out skill of the tag block beyond the original base and its rotated controls."),
    "R42-TP160-waves": ("A+B", "Forecast of outside ratings and added skill on the 511-writer event sample."),
    "R42-TP160-events": ("A+B", "Forecasts of writer ratings and added skill of topics and tags."),
    "R42-TP160-coso": ("A+B", "Forecasts of three social scores and added skill of the combined features."),
}

REREAD = {"R39-" + name: "R42-TP163-" + name for name in
          ("TP102c-events", "TP102c-chat", "TP97b", "TP97a", "TP94h", "TP94b", "TP94a", "TP95")}
BLOG = {"TP90", "TP87-held-tables", "TP70", "TP43-all", "TP52", "R41-TP136-needs-long"}
EARLY = {
    "E-attention-row1": "docs/exchange/r48/Attention.md",
    "E-TP10-features": "engine/validation/readers-envent-finetuned-2026-11.json",
    "E-TP16": "engine/validation/readers-worry-2026-11.json",
    "E-TP26": "engine/validation/readers-worry-transfer-2026-11.json",
    "E-TP23-fine": "docs/exchange/r48/TP23-fine-47.md",
}
LEDGER_IDS = {name: "E-" + suffix for name, suffix in {
    "TP34-word-lifts": "TP34-20261120", "TP35-suddenness": "TP35-20261120", "TP39": "TP39-20261121",
    "TP43-all": "TP43-ALL-20261121", "TP48": "TP48-20261123", "TP50": "TP50-20261123",
    "TP51": "TP51-20261123", "TP52": "TP52-20261123", "TP55": "TP55-20261122",
}.items()}


def select(table):
    require_pin(table, TABLE_PIN)
    with table.open(encoding="utf-8-sig", newline="") as f:
        chosen = [(i, row) for i, row in enumerate(csv.DictReader(f), 1)
                  if row["repository"] == "tompathy (engine)" and re.search(r"\bgreen\b", row["colour"], re.IGNORECASE)]
    if len(chosen) != 50 or {row["study"] for _, row in chosen} != QUANTITIES.keys():
        raise ValueError("The 50 eligible rows differ from the reviewed table")
    return chosen


def prepare(repo, intake):
    """Write an immutable source-and-method index. No participant rows or fits are used."""
    dates = dict(re.findall(r"^\| \[([^\]]+)\]\([^)]+\) \| (\d{4}-\d\d-\d\d) \|",
                            (repo / "docs/exchange/HELD_RESULTS_INVENTORY.md").read_text("utf8"), re.MULTILINE))
    ledger = {r["id"]: r["date"] for r in map(json.loads, (repo / "engine/validation/EVIDENCE_LEDGER.jsonl").read_bytes().splitlines())}
    entries = []
    for ordinal, row in select(intake / TABLE):
        key = row["study"]
        form, metric = QUANTITIES[key]
        parent_control = key if key.startswith("R42-") else REREAD.get(key)
        if key in EARLY:
            report, when = EARLY[key], row["date"]
        elif key in LEDGER_IDS:
            report, when = f"docs/exchange/result-sheets/{key}.md", ledger[LEDGER_IDS[key]]
        else:
            report, when = f"docs/exchange/r48/{key}.md", dates[key]
        date.fromisoformat(when)
        entry = {"study": key, "sourceRecord": ordinal, "date": when, "form": form, "registeredQuantity": metric,
                 "sourceDate": row["date"], "sourceColour": row["colour"], "originalReport": report,
                 "originalReportPin": lane.pin(repo / report), "blogOpenings": key in BLOG}
        if parent_control:
            sheet = f"docs/exchange/r48/{parent_control}.md"
            entry.update(disposition="use filed controls", control=parent_control, controlSheet=sheet,
                         controlSheetPin=lane.pin(repo / sheet))
        elif key == "R39-TP104b":
            entry.update(disposition="await registered reread", control="R42-TP163-TP104b")
        elif form not in ("A", "B", "C", "A+B"):
            entry.update(disposition="original metric needs a matching audit procedure")
        else:
            entry.update(disposition="check original row-level control coverage")
        entries.append(entry)
    entries.sort(key=lambda e: (e["date"], e["sourceRecord"]))
    manifest = {"unit": "TP181-class", "sourcePin": TABLE_PIN, "rows": entries}
    dest = intake / REGISTRY
    if dest.exists():
        if lane.read(dest) != manifest:
            raise ValueError("Earlier source or route review differs")
    else:
        lane.write(dest, manifest)
    return manifest


def classify(week):
    intake = week / "week42/intake"
    table = select(intake / TABLE)
    require_pin(intake / REGISTRY, REGISTRY_PIN)
    manifest = lane.read(intake / REGISTRY)
    original = {r["study"]: (ordinal, r["colour"]) for ordinal, r in table}
    rows = manifest["rows"]
    if (manifest["sourcePin"] != TABLE_PIN or len(rows) != 50
            or {r["study"] for r in rows} != QUANTITIES.keys()
            or [(r["date"], r["sourceRecord"]) for r in rows] != sorted((r["date"], r["sourceRecord"]) for r in rows)):
        raise ValueError("Unbound audit source or chronological order")
    for r in rows:
        key = r["study"]
        form, metric = QUANTITIES[key]
        if (original[key] != (r["sourceRecord"], r["sourceColour"]) or (r["form"], r["registeredQuantity"]) != (form, metric)
                or r["blogOpenings"] != (key in BLOG)):
            raise ValueError("Reviewed audit item differs: " + key)
    counts = dict(Counter(r["disposition"] for r in rows))
    return {"sourcePin": TABLE_PIN, "reviewPin": lane.pin(intake / REGISTRY), "rows": rows, "counts": counts,
            "total": len(rows), "round42": sum(r["study"].startswith("R42-") for r in rows),
            "blogRows": sum(r["blogOpenings"] for r in rows), "auditVerdicts": 0,
            "limit": "The source counts a row containing green even when other parts missed. No fresh kept or gone call enters the first-fifteen rule here."}
