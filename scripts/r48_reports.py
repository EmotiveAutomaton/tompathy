"""Build the R48 reports and digest using only released, versioned aggregate tables."""

import argparse
import hashlib
import json
import re
import subprocess
from dataclasses import dataclass
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALID = "engine/validation/"
EXCHANGE = "docs/exchange/"
FOLDER = EXCHANGE + "r48/"
SEED = VALID + "EVIDENCE_LEDGER_SEED_R29.jsonl"
COAUTHOR = "Stanford CoAuthor, public download. The original intake recorded internal research use and no express redistribution grant."
STORIES = "Story Commonsense/ROCStories, public download with no dataset licence stated in the held release. The transfer source is Crowd-enVENT (CC BY 4.0)."
ISEAR = "ISEAR, publicly obtainable under noncommercial research terms."
P_LIMIT = "Individual records, texts, identities and fitted personal weights stay with the source. All available group statistics are reportable under DC."
SCRIPT = "[Report builder](../../../scripts/r48_reports.py)"


class Store:
    def __init__(self, revision=None):
        self.revision = revision

    def read(self, path):
        if self.revision:
            return subprocess.check_output(
                ["git", "show", f"{self.revision}:{path}"], cwd=ROOT
            )
        return (ROOT / path).read_bytes()

    def tables(self, stem):
        return json.loads(self.read(aggregate(stem)))

    def files(self, prefix):
        if self.revision:
            return set(
                subprocess.check_output(
                    ["git", "ls-tree", "-r", "--name-only", self.revision, prefix],
                    cwd=ROOT,
                )
                .decode()
                .splitlines()
            )
        return {
            p.relative_to(ROOT).as_posix()
            for p in (ROOT / prefix).rglob("*")
            if p.is_file()
        }


def aggregate(stem):
    return VALID + stem + "-2026-11.json"


def fmt(x):
    if isinstance(x, float):
        return f"{x:.7g}"
    if isinstance(x, list):
        return "[" + ", ".join(fmt(v) for v in x) + "]"
    return "unavailable" if x is None else str(x)


def table(headers, rows):
    def line(row):
        return (
            "| "
            + " | ".join(fmt(x).replace("|", r"\|").replace("\n", " ") for x in row)
            + " |"
        )

    return "\n".join(
        [line(headers), line(["---"] * len(headers)), *(line(r) for r in rows)]
    )


def measured(row):
    return f"{fmt(row['value'])} {fmt(row['interval'])}"


@dataclass
class Report:
    code: str
    day: str
    question: str
    prediction: str
    source: str
    size: str
    quantities: str
    verdict: str
    headline: str
    limit: str
    held: str
    files: list
    status: str = "in full"
    source_class: str = "P"
    details: dict | None = None

    def render(self):
        links = " · ".join(f"[{Path(p).name}](../../../{p})" for p in self.files)
        limit_label = "**5. Limit.**"
        if self.code.startswith("R39-") or re.fullmatch(
            r"TP(?:6[1-9]|[78][0-9]|9[01])(?:-[\w-]+)?|(?:G14r|G16|Q30)-coverage",
            self.code,
        ):
            limit_label += "\n\nLimit:"
        preamble = (
            "This is a demonstration in authored text, not evidence about people.\n\n"
            if self.code in ("R43-TP244", "R44-TP248-menu-demo")
            else ""
        )
        if self.code.startswith(("R44-", "R45-", "R46-", "R47-", "R48-", "R49-", "R50-")):
            sheet = self.details
            return f"""{preamble}# {self.code} · {self.question}

**1. Question and registration.** {self.question} {self.prediction}

**2. Sample and exclusions.** {self.source} {self.size}

**3. Calibration.** {sheet["gate"]}

**4. Result.** **{self.verdict}.** {self.headline}

{self.quantities}

**5. Competing explanations.** {sheet["prior"]}

**6. Engine decision.** {sheet["decision"]}

**7. Scope.** {sheet["limit"]}

{links} · {SCRIPT}
"""
        return f"""{preamble}# {self.code} · {self.question}

**1. Question and prediction.** {self.question} {self.prediction}

**2. Source and size.** Class {self.source_class}. {self.source} {self.size}

**3. Registered quantities.**

{self.quantities}

**4. Verdict.** **{self.verdict}.** {self.headline}

{limit_label} {self.limit}

**6. Withholding and release.** {self.held}

**7. Tables and code.** {links} · {SCRIPT}
"""


LEGACY = [
    (
        "W1",
        "Do converted weights preserve pause scores at the required speed?",
        "speed-weightonly",
        ["E-W1-weightonly"],
    ),
    (
        "Attention",
        "Does word surprise predict pauses beyond the reference model?",
        "attention-stops",
        ["E-attention-row1", "E-attention-row2-history", "E-attention-row3-donor"],
    ),
    (
        "AI-involvement",
        "Can the reader distinguish accepted suggestions from writer-typed sentences?",
        "ai-involvement",
        ["E-ai-involvement-row1", "E-ai-involvement-row2-history"],
    ),
    (
        "History",
        "Do more earlier writing sessions improve pause prediction?",
        "history-ladder",
        ["E-history-ladder"],
    ),
    (
        "TP18",
        "Do added local word features improve pause prediction?",
        "readers-attention-features",
        ["E-TP18"],
    ),
    (
        "TP18-probe",
        "Does the fixed-third probe improve pause prediction?",
        "readers-attention-probe",
        ["E-TP18-probe"],
    ),
    (
        "TP19",
        "Do reader scores or earlier picks predict writers’ next decisions?",
        "readers-choices",
        ["E-TP19-reader", "E-TP19-history"],
    ),
    (
        "TP25",
        "Can a gate detect stakes and stay quiet on neutral texts?",
        "readers-stakes-gate",
        ["E-TP25"],
    ),
    (
        "TP27",
        "Does the pause residual recover a stop derived from the same interval?",
        "readers-pause-remainder-diagnostic",
        ["E-TP27"],
    ),
]


def legacy_reports(s, seed):
    for code, question, stem, ids in LEGACY:
        evidence = [seed[k] for k in ids]
        first = evidence[0]
        d = s.tables(stem)
        body = table(
            ["Registered row", "Estimate", "Interval", "Size", "Rule", "Verdict"],
            [
                [
                    r[k]
                    for k in ("label", "estimate", "interval", "data", "bar", "verdict")
                ]
                for r in evidence
            ],
        )
        headline = first["estimate"] + ". Interval " + first["interval"] + "."
        verdict = first["verdict"]
        if code in ("History", "TP18", "Attention", "AI-involvement"):
            body += "\n\n" + table(
                [
                    "Comparison",
                    "Baseline AUC",
                    "Reader AUC",
                    "Gain",
                    "Writer interval",
                    "Writers",
                ],
                [
                    [
                        r.get("name", r.get("k", r.get("id"))),
                        r.get("baseline"),
                        r.get("engine"),
                        r.get("gain"),
                        r.get("interval"),
                        r.get("clusters"),
                    ]
                    for r in d["rows"]
                ],
            )
        if code == "AI-involvement":
            verdict = "mixed"
        if code == "W1":
            e = d["gates"]["e"]
            headline = f"Paired AUC difference {fmt(e['gain'])} {fmt(e['interval'])} across {e['clusters']} writers. The two-thread speed target was missed."
            body += (
                "\n\n"
                + headline
                + "\n\n"
                + table(
                    ["Fixture", "Threads", "Seconds per 3,000 words"],
                    [
                        [r["frozenText"], r["threads"], r["secondsPer3000Words"]]
                        for r in d["measurements"]
                    ],
                )
            )
            verdict = "parity passed, speed missed"
        if code == "TP19":
            body += "\n\n" + table(
                ["Model", "Choice accuracy", "Choice log loss", "Handling log loss"],
                [
                    [
                        k,
                        r["choice_accuracy"],
                        r["choice_log_loss"],
                        r["handling"]["mean_log_loss"],
                    ]
                    for k, r in d["rows"].items()
                ],
            )
        if code == "TP25":
            body += "\n\n" + table(
                ["Source", "Units", "Tagged positive", "Sensitivity", "Silence"],
                [
                    [k, r["n"], r.get("positive"), r.get("sensitivity"), r["silence"]]
                    for k, r in (d["rows"] | d["neutral"]).items()
                ],
            )
        yield Report(
            code,
            first["date"],
            question,
            "Registered comparison: " + first["bar"] + ".",
            STORIES + " GoEmotions uses Apache 2.0." if code == "TP25" else COAUTHOR,
            first["data"] + ".",
            body,
            verdict,
            headline,
            first["limit"],
            P_LIMIT,
            [aggregate(stem), SEED],
        )


def tag_reports(s, seed):
    cohort = s.tables("readers-tp42")["estimate"]["crowd-enVENT"]
    for rung, evid in [
        ("bow", "bow"),
        ("frozen", "frozen"),
        ("fine-23", "fine"),
        ("fine-47", "fine"),
        ("fine-71", "fine"),
    ]:
        stem = "readers-need-" + rung
        d = s.tables(stem)
        a, t = d["story"], d["transfer"]
        qty = table(
            ["Twin pair", "Ratings AUC", "Needs AUC", "Both AUC", "Gain"],
            [
                [k, v["ratings"], v["needs"], v["ratings+needs"], v["gain_from_needs"]]
                for k, v in t["twins"].items()
            ],
        )
        qty += "\n\n" + table(
            [
                "Story tag (acceptance is the current name for belonging)",
                "Held-out AUC",
            ],
            a["auc"].items(),
        )
        qty += (
            "\n\nThirteen-label macro-F1: "
            + ", ".join(
                f"{k} {fmt(v)}" for k, v in t["thirteen_labels_macro_f1"].items()
            )
            + "."
        )
        head = f"Mean twin gain {fmt(t['mean_gain'])}, with {t['pairs_ge_03']} qualifying pairs. Story AUC {fmt(a['mean_auc'])}. No sampling interval was computed."
        row = seed["E-TP23-" + evid]
        yield Report(
            "TP23-" + rung,
            row["date"],
            "Do story tags improve separation of similar feelings?",
            "Mean transfer AUC gain must reach 0.06 and four pairs must gain at least 0.03. Encoders must also reach story AUC 0.76.",
            STORIES,
            row["data"]
            + f". Story author identities are unavailable. The transfer cohort has {cohort['writers']:,} writers.",
            qty,
            "passed" if d["qualifies"] else "failed",
            head,
            "The story folds are story-disjoint. Transfer tests reuse a common event cohort. Seed spread measures training variability.",
            P_LIMIT,
            [aggregate(stem), SEED],
        )
    profiles = s.tables("readers-need-frozen")["transfer"]["label_profiles_sd"]
    tags = list(next(iter(profiles.values())))
    head = f"The frozen reader's status tag for pride was {fmt(profiles['pride']['status'])} standard deviations above its cohort mean. No sampling interval was calculated."
    yield Report(
        "TP23-profiles",
        seed["E-TP23-profiles"]["date"],
        "Which story-trained tags distinguish the assigned event labels?",
        "Descriptive profiles with no per-tag pass threshold.",
        STORIES,
        f"{cohort['textsWithWriter']:,} event reports from {cohort['writers']:,} writers.",
        table(
            ["Tag", *profiles],
            [[tag, *[v[tag] for v in profiles.values()]] for tag in tags],
        ),
        "descriptive",
        head,
        "Each value is a standardized group contrast from the same trained reader.",
        P_LIMIT,
        [aggregate("readers-need-frozen"), aggregate("readers-tp42")],
    )


def feature_delivery(s):
    path = "docs/sounding-line-engine-features-2026-10-20/ENGINE_FEATURE_TABLE.json"
    d = json.loads(s.read(path))
    summary = []
    for row in d["rows"]:
        paired = (
            row.get("primary")
            or row.get("other_reliability")
            or row.get("paired_real_minus_fake", {})
        )
        ci = paired.get("ci95")
        if ci is None and "ci_low" in paired:
            ci = [paired["ci_low"], paired["ci_high"]]
        summary.append(
            [
                row["id"],
                paired.get("effect"),
                ci,
                paired.get("writers", row["real_identification"].get("writers")),
                row["real_identification"].get("accuracy"),
                row["fake_identification"].get("mean"),
                row["interpretation_status"],
            ]
        )
    info = d["dictionary"]["definitions"]
    counts = ", ".join(f"{v['count']} {k.replace('_', ' ')}" for k, v in info.items())
    head = f"{len(summary)} channel rows. The registered dictionary contains {counts}. Counts are exact."
    return Report(
        "EV4",
        "2026-10-23",
        "Which CoAuthor channel results and dictionary sizes reached the engine?",
        "Return measured identification and reliability alongside each source control.",
        COAUTHOR,
        "Each source contrast has its own support. Writer counts shown where available in the contrast or identification row.",
        table(
            [
                "Channel",
                "Effect",
                "Interval",
                "Writers",
                "Real identification",
                "Fake mean",
                "Original interpretation",
            ],
            summary,
        )
        + "\n\nThe linked table supplies reliability, projected record counts, shuffle controls and scope for each channel.",
        "descriptive",
        head,
        "A biased identity control invalidates the corresponding admission even when the measured contrast is positive.",
        "The receiver has the three dictionary sizes and ordered hashes. The literal dictionaries were never in its delivery. R48 releases statistical results. The archived feature definitions remain at source.",
        [path],
    )


def other_reports(s):
    legacy = s.tables("r48-legacy")
    c = legacy["coauthor"]
    size = f"{c['writers']} writer, {c['sessions']} session."
    head = f"{c['decisions']} decisions, {c['corrections']} correction and {c['fittedChoices']} fitted choices. No interval was estimated."
    yield Report(
        "CoAuthor-rehearsal",
        "2026-10-17",
        "Could the adapter reconstruct and fit choices from one writing session?",
        "Engineering rehearsal with no registered accuracy threshold.",
        COAUTHOR,
        size,
        head,
        "reconstructed",
        head,
        "One example verifies the adapter only.",
        P_LIMIT,
        [aggregate("r48-legacy")],
    )
    rows = legacy["baseFolds"]
    head = f"{len(rows)} completed folds cover {sum(r['heldOutLines'] for r in rows):,} held-out lines. No whole-study estimate or interval."
    yield Report(
        "TP23-base",
        "2026-11-19",
        "Does the optional base encoder meet the story and transfer thresholds?",
        "Use the same transfer and story bars as the other encoders.",
        STORIES,
        "Released counts are held-out character-lines. Story author identities are unavailable.",
        table(
            ["Fold", "Held-out lines", "Selected development AUC"],
            [[r["fold"], r["heldOutLines"], r["developmentAuc"]] for r in rows],
        ),
        "incomplete",
        head,
        "Development AUC selects the checkpoint and does not measure held-out transfer.",
        "The owner closed the run during the last fold. No final fit or combined estimate exists.",
        [aggregate("r48-legacy")],
        "in full for completed folds",
    )
    stem = "readers-refusals"
    d = s.tables(stem)
    m, a = d["matching"], d["stability"]
    head = f"Cross-prompt accuracy gain {fmt(m['gain'])} {fmt(m['interval'])}. Within-writer stability gain {fmt(a['gain'])} {fmt(a['interval'])}."
    yield Report(
        "TP32",
        "2026-11-20",
        "Are refusals stable within writers and useful for identifying them across prompts?",
        "Stability must clear zero and the matching gain must reach 0.030.",
        COAUTHOR,
        f"{m['writers']} writers and {m['sessions']:,} sessions in the matching comparison.",
        f"Baseline accuracy {fmt(m['baseline'])}, augmented accuracy {fmt(m['augmented'])}. "
        + head,
        "mixed",
        head,
        "Matching applies only to writers with enough eligible sessions.",
        P_LIMIT,
        [aggregate(stem)],
    )
    stem = "readers-tp42"
    d = s.tables(stem)
    c = d["estimate"]["CoAuthor"]
    rows = []
    for k, v in d["estimate"].items():
        if "writers" in v:
            rows.append(
                [
                    k,
                    v["writers"],
                    v["textsWithWriter"],
                    *[
                        (v[key] or {}).get("authors")
                        for key in ("atLeast20", "multipleDates", "both")
                    ],
                ]
            )
        else:
            rows.append([k, v["unavailable"], None, None, None, None])
    head = f"CoAuthor has {c['both']['authors']} writers meeting both requirements. Blogs have {d['estimate']['Blog Authorship Corpus']['both']['authors']:,}. Exact census counts have no sampling interval."
    yield Report(
        "TP42",
        "2026-11-21",
        "How many writers have enough texts on more than one date?",
        "Fewer than 200 qualifying writers in each source.",
        COAUTHOR + " " + STORIES,
        f"CoAuthor contributed {c['textsWithWriter']:,} sessions from {c['writers']} writers. The table lists the other released cohorts separately.",
        table(
            [
                "Source",
                "Writers or reason unavailable",
                "Texts",
                "At least 20 texts",
                "Multiple dates",
                "Both",
            ],
            rows,
        ),
        "failed",
        head,
        "Releases overlap and writer identifiers vary by source.",
        "Story Commonsense lacks writer identities. Computing its longitudinal count requires an actual writer key.",
        [aggregate(stem)],
    )
    stem = "readers-tp44"
    d = s.tables(stem)
    data = d["estimate"]["TP44"]
    allrows, repeat = data["table1"], data["table2"]
    p = allrows["all"]["pleasantness"]
    head = f"Pleasantness rho {measured(p)} in {p['reports']:,} reports. Style-cleared split-half rho {measured(repeat['styleCleared']['mean'])}."
    body = table(
        [
            "Feeling code",
            "Pleasantness rho [95% interval]",
            "People",
            "Reports",
            "Suddenness rho [95% interval]",
            "People",
            "Reports",
        ],
        [
            [
                k,
                measured(v["pleasantness"]),
                v["pleasantness"]["people"],
                v["pleasantness"]["reports"],
                measured(v["suddennessVsReversedExpectedness"]),
                v["suddennessVsReversedExpectedness"]["people"],
                v["suddennessVsReversedExpectedness"]["reports"],
            ]
            for k, v in allrows.items()
        ],
    )
    body += f"\n\nAcross feelings the uncleared mean was {measured(repeat['uncleared']['mean'])}. {repeat['fallbackCells']} country/city/feeling cells needed the country fallback. The source table includes responsibility means by answer, Pearson comparisons and tag intervals."
    body += "\n\n<details><summary>Responsibility means, secondary correlations and tag intervals</summary>\n\n"
    body += table(
        [
            "Feeling",
            "Cause category",
            "Reader feature",
            "Mean [95% interval]",
            "People",
            "Reports",
        ],
        [
            [k, cause, name, measured(val), val["people"], val["reports"]]
            for k, v in allrows.items()
            for cause, m in v["responsibilityMeans"].items()
            for name, val in m.items()
        ],
    )
    body += "\n\n" + table(
        [
            "Feeling",
            "Pearson pleasantness",
            "Pearson suddenness vs reversed expectedness",
        ],
        [
            [
                k,
                measured(v["pleasantness"]["pearson"]),
                measured(v["suddennessVsReversedExpectedness"]["pearson"]),
            ]
            for k, v in allrows.items()
        ],
    )
    body += (
        "\n\n"
        + table(
            ["Across-feeling tag", "Style cleared", "Uncleared"],
            [
                [k, measured(v), measured(repeat["uncleared"]["tags"][k])]
                for k, v in repeat["styleCleared"]["tags"].items()
            ],
        )
        + "\n\n</details>"
    )
    yield Report(
        "TP44",
        "2026-11-23",
        "Do reader features agree with own ratings and tag differences repeat across feelings?",
        "Reader ratings should agree with respondents and the style-cleared mean should repeat across feeling splits.",
        ISEAR,
        f"{p['people']:,} respondents. {repeat['completePeople']:,} complete and {repeat['incompletePeople']} incomplete respondents for the across-feeling analysis.",
        body,
        "passed" if all(d["verdict"].values()) else "mixed",
        head,
        "Ratings come from one questionnaire sitting. Within-feeling variation is limited.",
        P_LIMIT,
        [aggregate(stem)],
    )
    stem = "readers-tp54"
    d = s.tables(stem)
    head = f"Sadness slope {measured(d['responsibility']['sadness'])}. Fear slope {measured(d['responsibility']['fear'])}."
    yield Report(
        "TP54",
        "2026-11-23",
        "Does control distinguish sadness and fear from anger?",
        "Sadness should decline with control. The fear slope should stay within the registered equivalence margin.",
        "Crowd-enVENT (CC BY 4.0). " + ISEAR,
        f"{d['reports']:,} events from {d['writers']:,} writers in the measured arm.",
        table(
            ["Adjustment", "Outcome", "Slope [95% writer interval]"],
            [
                [k, tag, measured(v)]
                for k in ("responsibility", "highestNeed")
                for tag, v in d[k].items()
            ],
        ),
        "mixed",
        head,
        "The fear interval extends outside the equivalence margin.",
        "ISEAR: "
        + d["isear"]
        + ". This comparison requires an ordered event-control rating.",
        [aggregate(stem)],
    )
    access = legacy["heldAccess"]
    if access["sparkInPlace"] or access["sourceRowsRead"] or access["rawCopies"]:
        raise ValueError(
            "Held source access changed: reconcile Q30 and any registered aggregate before reporting"
        )
    coverage_stem = "readers-q30-recalled-coverage"
    coverage = s.tables(coverage_stem)
    story_arm = coverage["readerArms"]["loss"]
    sentence_arm = coverage["readerArms"]["sentence"]
    size = f"{coverage['stories']:,} recalled stories from {coverage['writers']:,} writers, comprising {coverage['sentences']:,} sentences."
    source = "Hippocorpus V3. The held public release states no dataset licence."
    coverage_table = table(
        ["Reading", "Scored", "Valid answers"],
        [
            ["Whole-story loss", story_arm["rows"], story_arm["valid"]],
            ["Sentence marks", sentence_arm["rows"], sentence_arm["valid"]],
            ["Frozen sentence scores", coverage["frozenSentences"]["rows"], "—"],
        ],
    )
    yield Report(
        "Q30-coverage",
        "2026-11-28",
        "How many recalled stories and sentences received readings?",
        "The scoring job registered a census of the available recalled-only source.",
        source,
        size,
        coverage_table,
        "complete",
        f"All {coverage['verifiedFiles']:,} terminal artifacts passed verification in place.",
        "Validity measures answer format. Accuracy, ordering and openness require their own comparisons.",
        "Only aggregate counts, timings and hashes leave the source. Imagined stories were excluded.",
        [aggregate(coverage_stem), "scripts/day_q30_coverage.py"],
    )
    openness_stem = "readers-tp76-openness"
    openness = s.tables(openness_stem)
    ranked = openness["tables"]
    bands = ranked["bands"]
    yield Report(
        "TP76",
        "2026-11-29",
        "Do curiosity and SEEKING track openness in long recalled stories?",
        "Curiosity should increase with self-rated openness. Report the timing operators and random-head comparison alongside it.",
        source,
        f"{size} {openness['census']['eligible']:,} writers had one consistent finite openness score. "
        f"{openness['census']['conflictingOrInvalidRatings']} were excluded for conflicting or missing ratings.",
        table(["Score", "Spearman rho [95% writer interval]", "ISO percentile (absolute)", "ROT percentile (absolute)"],
              [[k, measured(v), bands["iso"]["percentiles"][k], bands["rot"]["percentiles"][k]]
               for k, v in ranked["trained"].items()])
        + "\n\n" + table(["Control", "Sets", "95th percentile of the family maximum", "Pooled 97.5th percentile"],
                         [[k.upper(), v["sets"], v["family95"], v["cell975"]] for k, v in bands.items()])
        + "\n\nThe two independent calculations agreed. The earlier timing, order and peak results are in the "
          "[sentence timing](TP65.md), [loss order](TP85-stories.md) and [loss peak](TP66.md) reports.",
        "supported" if openness["curiosityPass"] else "unsupported",
        openness["verdict"] + " SEEKING was descriptive.",
        openness["limit"],
        "R48 permits all aggregate figures. The stories stay at source.",
        [aggregate(openness_stem), aggregate("readers-tp65-76-independent"), aggregate(coverage_stem), aggregate("readers-tp65-stories"),
         aggregate("readers-tp85-stories"), aggregate("readers-tp66-stories"),
         "docs/exchange/result-sheets/TP76-openness.md", "scripts/day_open_stats.py"],
    )
    centres = s.tables("readers-tp85-stories")["tables"]["comparisons"]
    peaks = s.tables("readers-tp66-stories")["results"]
    yield Report(
        "TP66-long",
        "2026-11-28",
        "Does FEAR precede SADNESS within long recalled losses?",
        "Loss should shift SADNESS later relative to FEAR against length-matched stories.",
        source,
        f"{size} {peaks['matched']} loss stories had an exact-length comparison.",
        table(
            ["Loss minus matched other", "Estimate [95% writer interval]"],
            [
                ["SADNESS minus FEAR centre (fraction of story length)", measured(centres["FEAR before SADNESS"]["difference"])],
                ["FEAR first, SADNESS last (share)", measured(peaks["peaks"]["fearEarlySadnessLate"]["difference"])],
            ],
        ),
        "inconclusive",
        "Both intervals include zero. The predicted shift was unresolved.",
        "Reader B identified loss. Positions measure the order of the written account.",
        "Aggregate estimates are released. The recalled accounts stay at source.",
        [aggregate("readers-tp85-stories"), aggregate("readers-tp66-stories"), "docs/exchange/result-sheets/TP66.md"],
    )
    stem = "r48-tmp2-source"
    raw = s.read(aggregate(stem))
    # Fixed released status only. Adding an eligible sealed table requires its own reviewed
    # registration and installed-gate receipt. There is no generic prose or row passthrough.
    if (
        hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
        != "cce9204fd40b913bf21e35d1c44b38ac19fc532fe5e98a72dc8a19a0a9c2e66e"
    ):
        raise ValueError("Unreviewed sealed release")
    d = json.loads(raw)
    if d["rows"] or d["gate"] != "skipped":
        raise ValueError("Unexpected sealed analytical rows")
    reason = f"Native exit {d['nativeExit']}, launcher exit {d['launcherExit']}, external gate {d['gate']}. Verify key uniqueness, timestamps and missing-value conventions inside the seal."
    yield Report(
        "TMP2-source",
        "2026-11-27",
        "Can the receiver bind the PANDORA source to its preregistered trait analysis?",
        "Source qualification only.",
        "PANDORA, Gjurković et al. (2021). Author terms permit aggregate public findings.",
        "The receiver released no analytical count.",
        "The released table is header-only. Counts for five trait fields, a reduced count and the pooled eligible share are unavailable.",
        "source unbound",
        "No estimate, interval or analytical size was released.",
        "The exit code does not isolate which source binding failed.",
        reason,
        [aggregate(stem)],
        "withheld: source binding failed",
        "S",
    )


def new_sentence_reports(s):
    stem = "readers-tp77-responsibility"
    r = s.tables(stem)
    rows = r["tables"]
    b = rows["B-writer"]
    yield Report(
        "TP77-responsibility",
        date.fromisoformat(r["ledger"][-8:]).isoformat(),
        "Do readers agree with writers about their own responsibility?",
        "The packet specified the comparison without a numerical pass threshold.",
        "Crowd-enVENT (CC BY 4.0).",
        f"{b['paired']:,} events from {b['writers']:,} writers in the full B comparison.",
        table(
            [
                "Comparison",
                "Paired events",
                "Writers",
                "Rank correlation (95% interval)",
                "Unweighted kappa (95% interval)",
                "Fraction in exact agreement",
            ],
            [
                [
                    k,
                    c["paired"],
                    c["writers"],
                    measured(c["rank"]),
                    measured(c["kappa"]),
                    c["exactAgreement"],
                ]
                for k, c in rows.items()
            ],
        )
        + "\n\nEach interval uses 2,000 whole-writer resamples. The aggregate includes every cell of each paired 1–5 table.",
        "descriptive",
        f"B and writer rank correlation {measured(b['rank'])}. Exact agreement {b['exactAgreement']:.1%}.",
        r["limit"],
        "W reached only the original source-order prefix before its memory stop. The full W estimate has no paired data beyond that prefix. Individual answers remain private.",
        [aggregate(stem), "scripts/rapid_responsibility.py"],
    )
    stem = "readers-tp77-q29"
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    c = r["coverage"]
    rows = r["tables"]
    when = rows["when"]
    summary = table(
        [
            "Forum prefix",
            "Paired",
            "Author clusters",
            "Kappa (95% interval)",
            "CW on prefix",
        ],
        [
            [field, cell["jointlyValid"], cell["clusters"], measured(cell), cell["CW"]]
            for field, cell in rows.items()
        ],
    )
    counts = table(
        [
            "Source",
            "Reader",
            "Reports in roster",
            "Sentences in roster",
            "Saved",
            "Valid",
            "Neither",
            "Ahead",
            "Landed",
            "Ongoing",
        ],
        [
            [
                src,
                reader,
                srcrow["reports"],
                srcrow["sentences"],
                srcrow["WSaved"] if reader == "W" else srcrow["sentences"],
                *[
                    srcrow[reader][k]
                    for k in ("valid", "none", "ahead", "already", "ongoing")
                ],
            ]
            for src, srcrow in c.items()
            for reader in ("B", "W")
        ],
    )
    yield Report(
        "TP77-Q29",
        date.fromisoformat(r["ledger"][-8:]).isoformat(),
        "Do the two readers agree on the new sentence marks?",
        "Timing was predicted to be usable under CW (kappa at least 0.60).",
        "Held-out GoEmotions forum comments and ISEAR. " + ISEAR,
        f"{when['jointlyValid']:,} paired forum sentences from {when['clusters']:,} author clusters. ISEAR contributed {c['isear']['sentences']:,} B readings; authors were not joined for an unpaired comparison.",
        summary + "\n\n" + counts,
        "partial",
        f"Timing kappa {measured(when)} on the forum prefix ({when['CW']} on that subset).",
        r["limit"],
        "The workstation reached its memory floor before finishing the forum or reaching ISEAR. A full-panel estimate requires the missing independent readings. The original job is closed.",
        [aggregate(stem), "scripts/rapid_q29_agreement.py"],
    )

    full_stem = "readers-tp77-forum-sentences"
    if aggregate(full_stem) in s.files(VALID):
        full = s.tables(full_stem)
        panels = full["tables"]
        rows = [[k, v["jointlyValid"], v["BOnly"], v["WOnly"], v["bothMissing"],
                 measured(v), v["CW"]] for k, v in panels.items()]
        quantities = table(["Field", "Both valid", "B only", "W only", "Neither", "Kappa [95%]", "Use"], rows)
        for k, v in panels.items():
            quantities += "\n\n" + table([k + " (B rows / W columns)", *v["levels"]],
                                         [[name, *counts] for name, counts in zip(v["levels"], v["contingency"], strict=True)])
        yield Report(
            "TP77-forum-sentences", date.fromisoformat(full["ledger"][-8:]).isoformat(),
            "How well do B and W agree across the full held-out forum sentence panel?",
            "Timing was predicted to be usable at kappa 0.60.", "GoEmotions held-out forum comments (Apache 2.0).",
            f"{full['source']['forumSentences']:,} sentences from {full['source']['writers']:,} author clusters, including 631 additional W answers.",
            quantities, panels["when"]["CW"], "Timing kappa " + measured(panels["when"]) + ".",
            full["limit"], "The prior prefix table is retained. All group counts are reported.",
            [aggregate(full_stem), "docs/exchange/result-sheets/TP77-forum-sentences.md"],
        )
    stem = "readers-tp65-q29"
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    f = r["forum"]
    contrasts = (
        "changeMinusNeither",
        "aheadMinusNeither",
        "landedMinusNeither",
        "aheadMinusLanded",
    )
    labels = [
        "Change minus neither",
        "Ahead minus neither",
        "Landed minus neither",
        "Ahead minus landed",
    ]
    rows = []
    counts = []
    for arm, panel in f["tables"].items():
        for channel in r["outputs"]:
            rows.append(
                [
                    arm,
                    channel,
                    *[
                        measured(panel["contrasts"][k]["outputs"][channel])
                        for k in contrasts
                    ],
                ]
            )
        for k, label in zip(contrasts, labels, strict=True):
            c = panel["contrasts"][k]
            counts.append(
                [
                    arm,
                    label,
                    c["eligibleSentences"],
                    c["eligibleReports"],
                    c["reportsWithBothClasses"],
                    c["writersWithBothClasses"],
                ]
            )
    primary = f["tables"]["B"]["contrasts"]["aheadMinusLanded"]
    both = f["tables"]["agreement"]["contrasts"]["aheadMinusLanded"]
    yield Report(
        "TP65-Q29",
        date.fromisoformat(r["ledger"][-8:]).isoformat(),
        "Do channel readings differ between look-ahead and landed forum sentences?",
        "SADNESS was predicted higher on landed sentences. The six channel-specific timing predictions and the change-versus-neither comparison were registered before Q29.",
        "Held-out GoEmotions forum comments. " + ISEAR,
        f"{f['sentences']:,} sentences in {f['reports']:,} complete comments and {f['writers']:,} author clusters. {f['lastReportSentencesExcluded']} sentences from incomplete comments excluded.",
        table(["Reading", "Channel", *labels], rows)
        + "\n\n"
        + table(
            [
                "Reading",
                "Contrast",
                "Eligible sentences",
                "Eligible comments",
                "Comments with both classes",
                "Author clusters with both",
            ],
            counts,
        )
        + "\n\nValues are position-adjusted within-comment differences with 95% intervals from 2,000 whole-writer resamples. Counts and intervals come from the released table.",
        "descriptive",
        f"SADNESS ahead minus landed {measured(primary['outputs']['SADNESS'])} using B and {measured(both['outputs']['SADNESS'])} on agreement.",
        r["limit"],
        f"ISEAR has {r['coverage']['isear']['B']['valid']:,} valid B marks and no W marks. Independent readings would be needed for a reliability-gated contrast. Q29 did not score worry.",
        [aggregate(stem), "scripts/rapid_q29_contrasts.py"],
    )


def blog_sentence_report(s):
    stem = "readers-tp77-q31"
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    when = r["tables"]["when"]
    yield Report(
        "TP77-Q31",
        date.fromisoformat(r["ledger"][-8:]).isoformat(),
        "Do B and W agree on sentence changes in blog openings?",
        "Usable agreement requires kappa of at least 0.60 under CW.",
        "Blog Authorship Corpus, dated openings and a separate high-SADNESS candidate set.",
        f"{r['openings']:,} openings from {r['authors']:,} authors, with {r['WSaved']:,} W marks in roster order.",
        table(
            ["Field", "Jointly valid", "Prefix authors", "Kappa (95% interval)", "CW"],
            [
                [k, v["jointlyValid"], v["clusters"], measured(v), v["CW"]]
                for k, v in r["tables"].items()
            ],
        )
        + "\n\n"
        + table(["B loss judgment", "Openings"], sorted(r["lossKindsB"].items())),
        "partial",
        f"Timing kappa {measured(when)} ({when['CW']}) on the saved overlap.",
        r["limit"],
        "All measured aggregate cells are available. W reached its memory floor before the loss arm.",
        [aggregate(stem), "scripts/rapid_q31_agreement.py"],
    )


def paired_report(s):
    from rapid_paired_report import render

    stem = "readers-tp73-paired"
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    brief, rows, limit = render(r)
    yield Report(
        "TP73-paired",
        date.fromisoformat(r["ledger"][-8:]).isoformat(),
        "How closely do two readers agree on the same blog authors?",
        "The paired comparison is descriptive. The registered B-only repeat prediction is recorded separately.",
        "Blog Authorship Corpus, dated openings with saved B and W readings.",
        f"{r['authors']:,} complete authors and {r['posts']:,} openings. Ten openings per date half.",
        "\n".join(rows)
        + "\n\nPearson correlations with 95% intervals from 2,000 whole-author resamples.",
        "descriptive",
        brief,
        limit,
        "Every aggregate estimate is available in the linked table. Per-opening scores and author identifiers remain private.",
        [
            aggregate(stem),
            "scripts/rapid_paired_controls.py",
            "scripts/rapid_paired_moments.py",
        ],
    )


def highest_report(s):
    from rapid_highest_report import render

    stem = "readers-tp61-highest"
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    brief, rows, limit = render(r)
    yield Report(
        "TP61-highest",
        date.fromisoformat(r["ledger"][-8:]).isoformat(),
        "Does a writer’s highest group repeat beyond random dealing?",
        "The trained excess was predicted to fall inside the rotated control band.",
        "Blog Authorship Corpus. Each author has openings in both original date halves.",
        f"{r['authors']:,} writers, {r['openings']:,} opening occurrences, {r['distinctOpenings']:,} distinct openings.",
        "\n".join(rows)
        + f"\n\nIntervals use {r['draws']:,} whole-writer resamples. Each band uses {r['setsPerFamily']:,} complete sets.",
        "outside predicted band on point estimate, unresolved under CX",
        brief,
        limit,
        "All group estimates are released. Individual openings, author scores and weights stay private.",
        [
            aggregate(stem),
            "scripts/rapid_highest_need.py",
            "scripts/rapid_opening_scale.py",
        ],
    )


def dated_matching_report(s):
    from rapid_date_report import render

    stem = "readers-tp61-date-matching"
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    brief, rows, limit = render(r)
    yield Report(
        "TP61-date-matching",
        date.fromisoformat(r["ledger"][-8:]).isoformat(),
        "How well do linear tags repeat and match writers across dates?",
        "Read matching at five openings and compare it with both random-head families at each size.",
        "Blog Authorship Corpus, TP45 dated openings and original candidate folds.",
        f"{r['sizes']['5']['authors']:,} authors at five openings per half and {r['sizes']['40']['authors']:,} at forty.",
        "\n".join(rows)
        + f"\n\nThe intervals use {r['draws']:,} whole-writer draws. Each control band uses {r['setsPerFamily']:,} sets.",
        "descriptive",
        brief,
        limit,
        "The public table includes each estimate, control median, band and percentile. Private writer-level outputs stay local.",
        [
            aggregate(stem),
            "scripts/rapid_date_matching.py",
            "scripts/rapid_date_report.py",
        ],
    )


def ceiling_report(s):
    stem = "readers-tp81-ceilings"
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    t = r["tables"]
    grids = t["grids"]
    primary = grids["items"]
    total = len(t["outputs"]) * len(t["traits"])
    below, excluded = primary["belowPointTwo"], primary["nullStands"]
    rotation = [*t["rotatedBands"], None]
    quantities = [
        table(
            [
                "Trait reliability assumption",
                "Ceiling below .20",
                "Bound below .30",
                "Bound .30 or higher",
            ],
            [
                [k, g["belowPointTwo"], g["nullStands"], total - g["nullStands"]]
                for k, g in grids.items()
            ],
        ),
        "Retest assumptions are low .62, mean .72 and high .77. A bound below .30 rules out an absolute latent association of .30 under that correction.",
        table(
            ["Trait", "Writers", "Reflected item correlation", "Two-item reliability"],
            zip(
                t["traits"],
                t["traitWriters"],
                t["itemCorrelation"],
                t["itemReliability"],
                strict=True,
            ),
        ),
        "The table below gives reliability for one report and for a writer’s mean. Intervals use 2,000 whole-writer draws. The split-half column averages 50 splits. The last column gives the 2.5th, 50th and 97.5th percentiles across 200 rotated head sets. Worry uses a separate encoder.",
        table(
            [
                "Output",
                "One report (ICC)",
                "Writer mean",
                "95% interval",
                "Split half",
                "Plain ANOVA diagnostic",
                "Rotated band",
            ],
            zip(
                t["outputs"],
                t["icc"],
                t["reliability"],
                t["writerInterval"],
                t["splitHalf"],
                t["plain"],
                rotation,
                strict=True,
            ),
        ),
        "Each cell below gives the item-based ceiling, the corrected bound on the absolute association and the number of reports per writer needed for a ceiling of .30. The linked aggregate gives these three quantities under all four trait assumptions.",
        table(
            ["Output", *t["traits"]],
            [
                [
                    name,
                    *[
                        " / ".join(
                            fmt(primary[k][i][j])
                            for k in ("ceilings", "bounds", "reportsNeeded")
                        )
                        for j in range(len(t["traits"]))
                    ],
                ]
                for i, name in enumerate(t["outputs"])
            ],
        ),
    ]
    family_file = aggregate("readers-tp81-family")
    family_files = []
    if family_file in s.files(VALID):
        supplement = s.tables("readers-tp81-family")
        if supplement["originalReceiptPin"] != r["sourceReceiptPin"]:
            raise ValueError("TP81 count interval uses a different source")
        family_files.append(family_file)
        quantities.append(
            table(
                [
                    "Prediction",
                    "Observed count",
                    "95% writer interval",
                    "Draws",
                    "One-sided p",
                    "Near bar",
                ],
                [
                    [
                        who,
                        item["value"],
                        item["interval"],
                        item["validDraws"],
                        item["pAboveBar"],
                        item["nearBar"],
                    ]
                    for who, item in supplement["tests"].items()
                ],
            )
        )
    yield Report(
        "TP81",
        "2026-11-28",
        "How much could measurement noise hide in the trait comparisons?",
        "The thread predicted at least 73 low ceilings. The analyst predicted more than 100.",
        "Crowd-enVENT (CC BY 4.0), using the reports and trait items retained for TP63.",
        f"{t['reports']:,} reports from {t['writers']:,} writers. {t['oneReport']:,} supplied one report and {t['splitWriters']:,} supplied at least two.",
        "\n\n".join(quantities),
        "both point predictions missed",
        f"{below} of {total} item-based ceilings were under .20. The corrected bound was below .30 in {excluded} cells and left .30 open in {total - excluded}.",
        r["limit"],
        "Aggregate quantities are reported in full. Individual answers and writer-level arrays stay local.",
        [
            aggregate(stem),
            "scripts/day_ceiling_a.py",
            "scripts/day_ceiling_b.py",
            "docs/exchange/result-sheets/TP81.md",
            *family_files,
        ],
    )


def doing_report(s):
    stem = "readers-tp83-own-doing"
    if aggregate(stem) not in s.files(VALID):
        return
    result = s.tables(stem)
    panels = result["tables"]
    coefficients, cells, omissions = [], [], []
    for panel, arms in panels.items():
        for arm, values in arms.items():
            if arm == "verdict":
                continue
            for term, row in values["estimates"].items():
                dest = (
                    coefficients
                    if term in ("own", "standing", "interaction")
                    else cells
                )
                dest.append(
                    [
                        panel,
                        arm,
                        values["reports"],
                        values["writers"],
                        term,
                        row["value"],
                        row["interval"],
                        row["validDraws"],
                    ]
                )
            if arm == "all":
                omissions.append(
                    panel + ": " + (", ".join(values["omittedCellFeelings"]) or "none")
                )
    heads = [
        "Source",
        "Arm",
        "Reports",
        "Writers",
        "Term or cell",
        "Estimate (SD)",
        "95% writer interval",
        "Valid draws",
    ]
    primary = panels["envent"]["outsideFit"]
    own = primary["estimates"]["own"]
    yield Report(
        "TP83",
        "2026-11-28",
        "Does reported responsibility for an event predict the PRIDE reading?",
        "The curator predicted own responsibility alone, the results thread predicted standing alone, and the published account predicted both. The analyst predicted positive own responsibility outside the original fit.",
        "Crowd-enVENT (CC BY 4.0) and EmpatheticDialogues (CC BY-NC 4.0, research use).",
        f"The primary comparison used {primary['reports']:,} events from {primary['writers']:,} writers. The full source panels contained 6,600 events and 24,850 chat situations.",
        "Each coefficient expresses change in standard deviations. All main fits remove the 19 tag directions from the fixed PRIDE head and account for assigned feeling. The plainTags arm uses the original PRIDE output with the mean of six standing tags. The positive chat arm contains proud, joyful and trusting.\n\n"
        + table(heads, coefficients)
        + "\n\nThe four cells cross low (1–2) or high (4–5) responsibility with standing rising or otherwise. Means combine eligible assigned feelings by their cell sample sizes. Feelings with a missing cell were omitted. "
        + " · ".join(omissions)
        + ".\n\n"
        + table(heads, cells),
        "own responsibility positive",
        f"Own responsibility coefficient {own['value']:.3f} [{own['interval'][0]:.3f}, {own['interval'][1]:.3f}]. The interval excludes the ±0.05 equivalence range. Both coefficients are positive, with standing descriptive under CW.",
        result["limit"],
        "All aggregate estimates and intervals are filed. Individual texts, ratings, forecasts and fitted arrays stay private.",
        [
            aggregate(stem),
            "docs/exchange/result-sheets/TP83.md",
            "scripts/day_doing_a.py",
            "scripts/day_doing_b.py",
        ],
    )


def short_order_report(s):
    stem = "readers-tp85-short"
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    rows = []
    for name, panel in r["tables"].items():
        for label, v in panel["comparisons"].items():
            rows.append(
                [
                    name,
                    label,
                    measured(v["loss"]),
                    measured(v["lengthMatchedOther"]),
                    measured(v["difference"]),
                    v["difference"]["validDraws"],
                    panel["links"].get(label, "—"),
                ]
            )
    yield Report(
        "TP85-short",
        "2026-11-28",
        "Does SEEKING come earlier in short written accounts of loss?",
        "The curator predicted SEEKING before RAGE before SADNESS. The theory thread predicted RAGE before SADNESS. The results thread added FEAR before SADNESS. The analyst expected no earlier SEEKING centre.",
        "Crowd-enVENT (CC BY 4.0) and EmpatheticDialogues (CC BY-NC 4.0, research use).",
        "216 loss texts among 2,247 recalled events and 1,700 among 13,286 chat situations, each at least two sentences long.",
        "A positive pair contrast means the first output comes earlier relative to the second in loss texts than in other texts of the same length. For a single output a negative contrast means it moves earlier. Intervals use 2,000 whole-writer draws.\n\n"
        + table(
            [
                "Source",
                "Output or order",
                "Loss [95% interval]",
                "Matched other [95% interval]",
                "Difference [95% interval]",
                "Valid draws",
                "Link verdict",
            ],
            rows,
        )
        + "\n\nThe three single-channel RAGE, FEAR and SADNESS rows and the two pairs ending in SADNESS from RAGE or FEAR reproduce TP66. They count once. SEEKING itself had an interval spanning zero on both sources. This leaves its absolute timing unresolved.",
        "full chain missed on both short sources",
        "On chat RAGE moved later. On recalled events SADNESS moved later. Neither source showed a clear earlier shift in SEEKING itself.",
        r["limit"],
        "Both short panels are filed in full. The blog windows and longer recalled stories await separate comparisons.",
        [
            aggregate(stem),
            "docs/exchange/result-sheets/TP85-short.md",
            "scripts/day_order_a.py",
            "scripts/day_order_b.py",
        ],
    )


def blog_order_report(s):
    stem = "readers-tp85-blog"
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    source = r["source"]["panels"]["blog"]
    result = r["tables"]["blog"]
    links = result["links"]
    rows = [
        [
            name,
            measured(v["loss"]),
            measured(v["lengthMatchedOther"]),
            measured(v["difference"]),
            v["difference"]["validDraws"],
            links.get(name, "—"),
        ]
        for name, v in result["comparisons"].items()
    ]
    yield Report(
        "TP85-blog",
        "2026-11-28",
        "Do the four outputs change order within longer accounts of loss?",
        "The curator predicted SEEKING before RAGE before SADNESS. The two threads predicted RAGE before SADNESS, with one also placing FEAR first. The analyst expected no earlier SEEKING centre.",
        "Blog Authorship Corpus, original Q20 windows and Q31 opening-level loss judgments.",
        f"{source['texts']:,} posts by {source['writers']:,} writers, with {source['windows']:,} windows. Reader B marked {source['lossTexts']:,} loss posts. {result['matchedLossTexts']:,} had a control of the same length.",
        table(
            [
                "Position or pair",
                "Loss [95% interval]",
                "Matched other [95% interval]",
                "Difference [95% interval]",
                "Valid writer draws",
                "Link verdict",
            ],
            rows,
        )
        + "\n\nWindow counts without both groups: "
        + (", ".join(map(str, result["unmatchedLengths"])) or "none")
        + ".",
        "full chain supported"
        if links["fullSeekingRageSadnessChain"]
        else "full chain missed",
        f"SEEKING before RAGE: {links['SEEKING before RAGE']}. RAGE before SADNESS: {links['RAGE before SADNESS']}. FEAR before SADNESS: {links['FEAR before SADNESS']}.",
        r["limit"],
        "Aggregate window summaries and counts only.",
        [
            aggregate(stem),
            "docs/exchange/result-sheets/TP85-blog.md",
            "scripts/day_order_a.py",
            "scripts/day_order_b.py",
        ],
    )


def story_order_report(s):
    stem = "readers-tp85-stories"
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    t = r["tables"]
    links = t["links"]
    census = [
        [group, length, cell["texts"], cell["writers"]]
        for group, group_counts in r["census"].items()
        for length, cell in group_counts.items()
    ]
    rows = [
        [
            name,
            measured(v["loss"]),
            measured(v["lengthMatchedOther"]),
            measured(v["difference"]),
            v["difference"]["validDraws"],
            links.get(name, "—"),
            "unresolved near zero"
            if v["difference"].get("nearBar")
            else "outside the one-SE margin",
        ]
        for name, v in t["comparisons"].items()
    ]
    yield Report(
        "TP85-stories",
        "2026-11-28",
        "Does SEEKING precede RAGE and SADNESS in recalled loss stories?",
        "The curator predicted SEEKING before RAGE before SADNESS. The theory thread predicted RAGE before SADNESS. The results thread also placed FEAR before SADNESS. The analyst expected no earlier SEEKING centre.",
        "Hippocorpus V3, recalled-only release. The held release states no dataset licence. R48 permits aggregate reporting.",
        f"{r['stories']:,} recalled stories from {r['writers']:,} writers and {r['sentences']:,} saved sentence readings. {t['matchedLossTexts']:,} loss stories had an exact-length control.",
        table(["Group", "Sentence count", "Stories", "Distinct writers"], census)
        + "\n\n"
        + table(
            [
                "Channel or pair",
                "Loss [95% interval]",
                "Matched other [95% interval]",
                "Difference [95% interval]",
                "Valid writer draws",
                "TP85 interval rule",
                "CX for difference",
            ],
            rows,
        )
        + "\n\nSentence counts without both groups: "
        + (", ".join(map(str, t["unmatchedLengths"])) or "none")
        + ". A resample can lose every comparison story at a represented loss length; its contrast is then unavailable. The RAGE-before-SADNESS interval favours the opposite order, but its nearest endpoint is 0.0036 from zero, inside one standard error (0.0069). That direction is unresolved under CX.",
        "Full chain supported"
        if links["fullSeekingRageSadnessChain"]
        else "Full chain missed",
        f"SEEKING before RAGE: {links['SEEKING before RAGE']}. RAGE before SADNESS: {links['RAGE before SADNESS']}. FEAR before SADNESS: {links['FEAR before SADNESS']}.",
        r["limit"],
        "Aggregate counts and numerical estimates. All wording and per-story results stayed on Spark.",
        [
            aggregate(stem),
            "docs/exchange/result-sheets/TP85-stories.md",
            "scripts/day_order_a.py",
            "scripts/day_order_b.py",
        ],
    )


def surprise_report(s):
    stem = "readers-tp86-surprise"
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    lines = []
    headline = []
    for panel, v in r["tables"].items():
        rows = [(k, measured(t)) for k, t in v["profile"].items()]
        for k in ("nearest", "threeNearest", "seekingPosition", "correlation"):
            if v[k] is not None:
                rows.append((k, measured(v[k])))
        lines += [
            f"**{panel}**. "
            + (
                "The nearest words by the other nine outputs were "
                + ", ".join(
                    f"{w['word']} ({w['distance']:.3f})" for w in v["nearestWords"]
                )
                if v["nearestWords"]
                else "SHAME was zero throughout this panel. The registered nine-output distance and nearest-word comparisons are undefined"
            )
            + f". {v['matchedTimingTarget']} target texts contributed to timing and {v['pairedRatings']} had a paired human and reader rating.",
            table(["Contrast or channel", "Estimate [95% interval]"], rows),
            table(
                [
                    "Rating arm",
                    "Reports",
                    "Suddenness AUC",
                    "Ten-output AUC",
                    "Difference",
                ],
                [
                    [
                        name,
                        a["reports"],
                        measured(a["suddenness"]),
                        measured(a["ten"]),
                        measured(a["difference"]),
                    ]
                    for name, a in v["auc"].items()
                ],
            ),
        ]
        headline.append(
            f"{panel} SEEKING versus its nearest word {measured(v['nearest'])}, timing {measured(v['seekingPosition'])}"
        )
    yield Report(
        "TP86",
        "2026-11-28",
        "Does SEEKING distinguish surprise from its nearest feeling?",
        "The published account predicts elevated SEEKING. The thread predicts later SEEKING and stronger discrimination by suddenness.",
        "EmpatheticDialogues (CC BY-NC 4.0, research use) and Crowd-enVENT (CC BY 4.0).",
        "1,279 of 24,850 chat situations and 550 of 6,600 events were assigned surprise.",
        "\n\n".join(lines),
        "source-specific",
        ". ".join(headline) + ".",
        r["limit"],
        "Aggregate profiles, estimates, intervals and fit sizes are public. Per-report ratings and forecasts stay local.",
        [
            aggregate(stem),
            "docs/exchange/result-sheets/TP86.md",
            "scripts/day_surprise_a.py",
            "scripts/day_surprise_b.py",
        ],
    )


def topic_report(s):
    stem = "readers-tp80-topic"
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    data = r["tables"]
    rows = []
    for k in ("100", "30", "300"):
        z = data["settings"][k]
        band = z["rotatedBand"]
        rows.append(
            [
                k,
                fmt(z["survivorSlope"]),
                fmt(z["trainedMedian"]),
                fmt([band["low"], band["high"]]),
                fmt(band["median"]),
                fmt(z["fractionOfRawLead"]),
                z["verdict"],
            ]
        )
    top = data["highestGroup"]
    yield Report(
        "TP80",
        "2026-11-28",
        "Does the trained tag repeat survive holding shared topics constant?",
        "The results thread predicted that the trained median would enter the rotated band. The analyst predicted that it would remain above while losing over half its lead.",
        "Blog Authorship Corpus, TP61 opening vectors and the original TP52 halves.",
        "372,842 opening occurrences across 5,426 writers. Median repeat uses 2,527 writers and highest-group matching uses 5,409.",
        table(
            [
                "K",
                "Survivor slope",
                "Median tag repeat",
                "Rotated 95% band",
                "Rotated median",
                "Fraction of original lead",
                "Decision",
            ],
            rows,
        )
        + "\n\nHighest-group description at K = 100:\n\n"
        + table(
            ["Quantity", "Estimate [95% writer interval]", "Rotated band"],
            [
                [
                    name,
                    measured(v),
                    fmt([v["rotatedBand"]["low"], v["rotatedBand"]["high"]]),
                ]
                for name, v in top.items()
            ],
        ),
        data["settings"]["100"]["verdict"],
        "The primary comparison is K = 100. K = 30 and K = 300 are sensitivity checks. The highest-group comparison is descriptive.",
        r["limit"],
        "The aggregate includes all per-tag repeats, calibration moments and cluster counts. Author-level means stay private.",
        [
            aggregate(stem),
            "docs/exchange/result-sheets/TP80.md",
            "scripts/day_topic_results.py",
            "scripts/day_topic_verify.py",
        ],
    )


def need_agreement_report(s):
    stem = "readers-tp88-need-agreement"
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    rows = [
        [
            panel,
            pair,
            field,
            t["selected"],
            t[field]["n"],
            t[field]["writers"],
            measured(t[field]["kappa"]),
            t[field]["tier"],
        ]
        for panel, pairs in r["tables"].items()
        for pair, t in pairs.items()
        for field in ("need", "change")
    ]
    primary = r["tables"]["combined"]["B-C"]
    yield Report(
        "TP88-agreement",
        "2026-11-28",
        "Can the two readers reproduce the need mark?",
        "Interim qualification uses original B and C on the registered sample. B's alternate wordings measure sensitivity.",
        "EmpatheticDialogues (CC BY-NC 4.0, research use) and Crowd-enVENT (CC BY 4.0).",
        "Reader C was assigned 1,000 chat situations and 500 recalled events. Two alternate B wordings used the same selected 1,000-report subset.",
        table(
            [
                "Source",
                "Pair",
                "Field",
                "Selected",
                "Jointly valid",
                "Writers",
                "Kappa [95% interval]",
                "Tier at point estimate",
            ],
            rows,
        ),
        f"need {primary['need']['tier']}, change {primary['change']['tier']}",
        "Only the combined B/C comparison supplies the interim DX tier. The confusion matrices and validity counts for every pairing are in the aggregate. The B/W comparison follows G16.",
        r["limit"],
        "Only aggregate counts and comparisons are released. Raw replies stay private.",
        [
            aggregate(stem),
            "docs/exchange/result-sheets/TP88-agreement.md",
            "scripts/day_need_agreement.py",
            "scripts/day_need_agreement_check.py",
        ],
    )


def component_report(s):
    stem = "readers-tp87-components"
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    rows = []
    for k, components in r["tables"]["components"].items():
        for component in components:
            salient = ", ".join(
                f"{t} ({component['loadings'][t]:+.3f})" for t in component["salient"]
            )
            rows.append(
                [
                    k,
                    component["anchor"],
                    fmt(component["halfCongruence"]),
                    "yes" if component["keptForNaming"] else "no",
                    salient or "none",
                ]
            )
    n = r["stableCounts"]["3"]
    yield Report(
        "TP87-components",
        "2026-11-28",
        "Which tag components recur across blog author halves?",
        "TP87 asks whether the full-panel components recur in separate sets of writers. This comparison is descriptive.",
        "Blog Authorship Corpus. The original TP70 length-adjusted author means and rotated component floor.",
        f"5,426 authors split into {r['source']['halfCounts'][0]:,} and {r['source']['halfCounts'][1]:,}.",
        table(
            [
                "Dimension",
                "Anchor",
                "Half congruence",
                "Eligible for naming",
                "Tags and signed loadings",
            ],
            rows,
        ),
        "descriptive",
        f"{n} of three components cleared 0.85 at the original rotated floor.",
        r["limit"],
        "Only aggregate loadings and counts are public. No author IDs or scores leave the private study area.",
        [
            aggregate(stem),
            "docs/exchange/result-sheets/TP87-components.md",
            "scripts/day_group_components.py",
            "scripts/day_group_components_check.py",
        ],
    )


def group_links_report(s, linear=False):
    card = "TP87-linear-map" if linear else "TP87-links"
    stem = "readers-" + card.lower()
    if aggregate(stem) not in s.files(VALID):
        return
    r = s.tables(stem)
    rows = []
    for channel, comparisons in r["tables"]["channels"].items():
        for kind, data in comparisons.items():
            for name, value in data["correlations"].items():
                rows.append(
                    [
                        channel,
                        kind,
                        name,
                        fmt(value) if value is not None else "unavailable",
                        fmt(data["winnerShare"][name])
                        if data["winnerShare"][name] is not None
                        else "unavailable",
                        "yes" if name in data["highest"] else "—",
                    ]
                )
    changes = ""
    if linear:
        changes = "\n\n" + table(
            [
                "Channel",
                "Highest using ranks",
                "Highest using linear scores",
                "Changed",
            ],
            [
                [
                    name,
                    ", ".join(v["rankBased"]),
                    ", ".join(v["linear"]),
                    "yes" if v["changed"] else "no",
                ]
                for name, v in r["highestComparison"].items()
            ],
        )
    yield Report(
        card,
        "2026-11-28",
        "Which registered linear map groups correlate most with each channel?"
        if linear
        else "Which groups and components correlate most with each channel?",
        "Ask 3 is descriptive. The analyst’s forecast concerns the separate topic-held grouping comparison.",
        "Blog Authorship Corpus, using original Q20 and Q21 opening scores and the TP70 blog cohort.",
        "5,426 authors and 372,842 opening occurrences.",
        table(
            [
                "Channel",
                "Comparison",
                "Group or anchor",
                "Spearman r",
                "Winner share",
                "Highest",
            ],
            rows,
        )
        + changes,
        "descriptive",
        "Map scores average standardized linear tag scores. The comparison table identifies changes from the earlier rank-based description."
        if linear
        else "Ten channels compared with the retained components and means of standardized tag ranks over 2,000 author draws. The map-group columns use a rank-based sensitivity.",
        r["limit"],
        "The table contains aggregate correlations and bootstrap proportions. Individual openings and author profiles remain private.",
        [
            aggregate(stem),
            f"docs/exchange/result-sheets/{card}.md",
            "scripts/day_group_links.py",
            "scripts/day_group_links_check.py",
        ],
    )


# December's Round 48 inputs share a directory with the earlier R48 report archive.
DEC29 = FOLDER + "dec29a/"
DEC29_RECEIPTS = {
    "TP281-bind": "27eeb896c6d7bfcd3cbbc7f8909dc265566a8d082ad1a662e6eadfba9aa5d692",
    "TP281-cal": "49f5326b9e9a8b52b8d3ad2d26709bad445685147f3aa90192e531081d56e88e",
    "TP281-twolayer": "76b218f625726f280926caa048b295512916eb93b19ee25f5200727c3b6d1844",
    "TP282-bind": "72c664a346bbdd7dd04300130d139f3ec5d140f798723990e630f7ece5ecedbd",
    "TP282-cal": "489122774665293840f807cc1f4de3cca769299421e07ad9c02e7e0a1c0765ae",
    "TP282-empathy-forage": "afd02ec81aed42b6e826ed0d43e78f8bf9db44265ed80890055ef666f094b54e",
    "TP283-cal": "4d0aba0398526bb94096d202f705dce58ddb136a8e751f9137113b9fc69476dd",
    "TP283-deep": "2b23bce131fb3bef4587f577e1c0ab99ed4744e1540c4cc3ae4f6870962d3a4e",
    "TP284-bind": "4fb9dc267ad6c95b39389f1f2d83b990bf6d2b85d42419c219ff6f0d8a16a9bb",
    "TP284-cal": "17f16359061fb17f0095e98b0b63deec4548eff0d93aa0b3d18c1092e157777f",
    "TP284-deep": "0f48ea12c842aec19b75f185a2646f188cffc6fcefdfa85917abd056b9d364b4",
    "TP285-bind": "f88d1a6549f8f2a26ed6313b3106412d5f5f48d3b50111afb585fab956226325",
    "TP285-cal": "8c7860b6f231983bf377b7c9fa6a6574530f65584e8c230e0f117577c9237028",
    "TP281-ext-length": "86ec0527e33114274390c31a15732ad8f73d30f8a44f00e1bd65805a71cfc7b1",
    "TP281-prosthetic-gpu": "66ab180ecddd1bf70be335ff77ad4803b42c502fd5aaf76dfb1ee51b2486fe5f",
    "TP282-arena-gpu": "8714bb958be4a88343ee8ca04a463931937fff75e0920b6198c952c6345e0113",
    "TP282-ext-traps": "9c8d36d52a0002552cef9cd3c2f35e6803bd908e5ceddd2d516e2c38cf2b7da5",
    "TP285-ext-largest": "426720d9b7e932f3d71839f8dfc678306df192ffd528292e8078cc57a50f338d",
    "TP285-reactions": "6223c70b125c6f31d8d0de1d44753f94a2f91bd2646442662aca0929b0b06a79",
    "TP285-transfer": "4e69b7445bf9babd2377036cd28b08da4bfaf279c9a13c4b353d7a7f11190931",
    "TP282-ext-disclosure": "7b2d9dfd286ef646b168e39af0b35eb4bcf23f518cc7fac68c927a2e844ebe4f",
    "TP281-test": "fc02df7470d60005d66a45d5ca202e41597b1d5165a5ae80f631b9b18dbcfd58",
    "TP282-test": "fc02df7470d60005d66a45d5ca202e41597b1d5165a5ae80f631b9b18dbcfd58",
    "TP283-test": "fc02df7470d60005d66a45d5ca202e41597b1d5165a5ae80f631b9b18dbcfd58",
    "TP284-test": "fc02df7470d60005d66a45d5ca202e41597b1d5165a5ae80f631b9b18dbcfd58",
    "TP285-test": "fc02df7470d60005d66a45d5ca202e41597b1d5165a5ae80f631b9b18dbcfd58",
}


def dec29_inputs(s):
    names = s.files(DEC29)
    if not names:
        return set()
    docs = {
        DEC29 + name for name in (
            "ARENA.md", "CARRIER.md", "CARRIER_SCHEMA.md", "GPT_PREFLIGHT_REVIEW.md",
            "HISTORY.md", "HOLM.json", "INTERACTION.md", "JOINT.md", "LARGEST.md",
            "PROTOCOL_NOTES.md", "REACTIONS.md", "REGISTRATION.md", "ROW_STATUS.md",
            "TRANSFER_B.md", "TRANSFER_HOLD.md", "TRANSFER_W.md", "TWO_LAYER.md",
            "UNITS.json", "DISCLOSURE.md",
        )
    }
    inventory = json.loads(s.read(DEC29 + "UNITS.json"))
    if inventory["identity"] != "r48/dec29a":
        raise ValueError("Unexpected December 29 identity")
    for key, pin in DEC29_RECEIPTS.items():
        path = f"{DEC29}results/{key}.json"
        item = json.loads(s.read(path))
        if (
            item["unit"] != key
            or key not in [*inventory["units"], "TP282-ext-disclosure"]
            or item["sourceReceiptPin"] != pin
            or item["packetPin"] != inventory["packet"]
        ):
            raise ValueError(f"Unbound December 29 aggregate: {key}")
        docs.add(path)
    if names - docs:
        raise ValueError("Unregistered December 29 input")
    return docs


def dec29_hold(s):
    first, full = (
        json.loads(s.read(f"{DEC29}results/TP284-{unit}.json"))["aggregate"]
        for unit in ("cal", "deep")
    )
    if first["passed"] or full["passed"] or first["loud"] or full["loud"]:
        raise ValueError("Inconsistent TP284 disposition")
    return f"""# R48-TP284-hold · Active preference inference withheld

**1. Question and registration.** Can eight selective comparisons identify a small coherent group?

**2. Sample and exclusions.** The [first 200](R48-TP284-cal.md) and [full thousand](R48-TP284-deep.md) are synthetic panels. The latter includes the former.

**3. Calibration.** Limits were six and 35 false splits respectively.

**4. Result.** **Held.** False splits numbered {first["false"]} and {full["false"]}. Active recovery was {first["active"]} of 200 against 190 required. Passive recovery was {first["passive"]} of 200. Tenfold amplitude caused zero takeovers.

**5. Competing explanations.** A split can be produced by sampling noise and threshold differences under a single population.

**6. Engine decision.** Keep the active-versus-passive human comparison and derived claims closed. Retain all controls.

**7. Scope.** The check concerns one operator on synthetic data. It cannot decide whether a minority population exists.
"""


def build(s):
    current = dec29_inputs(s)
    from day_author_reports import reports as author_reports
    from day_history import reports as history_reports
    from day_standing_reports import reports as standing_reports
    from r40_reports import reports as leg_reports
    from r41_reports import reports as round41_reports
    from week_block_reports import reports as week_reports

    seed = {
        r["id"]: r
        for r in (json.loads(line) for line in s.read(SEED).splitlines())
        if r["program"] == "engine"
    }
    reports = sorted(
        [
            *legacy_reports(s, seed),
            *tag_reports(s, seed),
            *other_reports(s),
            *new_sentence_reports(s),
            *paired_report(s),
            *highest_report(s),
            *dated_matching_report(s),
            *ceiling_report(s),
            *doing_report(s),
            *short_order_report(s),
            *blog_order_report(s),
            *story_order_report(s),
            *surprise_report(s),
            *topic_report(s),
            *need_agreement_report(s),
            *component_report(s),
            *group_links_report(s),
            *group_links_report(s, linear=True),
            *author_reports(s, Report, table, fmt, aggregate, VALID),
            *standing_reports(s, Report, table, aggregate, VALID),
            *history_reports(s),
            *week_reports(s, Report),
            *leg_reports(s, Report),
            *round41_reports(s, Report),
            *round41_reports(s, Report, root="docs/exchange/r42/", prefix="R42-"),
            *round41_reports(s, Report, root="docs/exchange/r43/", prefix="R43-"),
            *round41_reports(s, Report, root="docs/exchange/r44/", prefix="R44-"),
            *round41_reports(s, Report, root="docs/exchange/r45/", prefix="R45-"),
            *round41_reports(s, Report, root="docs/exchange/r46/", prefix="R46-"),
            *round41_reports(s, Report, root="docs/exchange/r47/", prefix="R47-"),
            *round41_reports(s, Report, root=DEC29, prefix="R48-"),
            *round41_reports(s, Report, root="docs/exchange/r49/dec30a/", prefix="R49-"),
            *round41_reports(s, Report, root="docs/exchange/r50/jan01a/", prefix="R50-"),
            *blog_sentence_report(s),
            feature_delivery(s),
        ],
        key=lambda r: (r.day, r.code),
        reverse=True,
    )
    if len({r.code for r in reports}) != len(reports):
        raise ValueError("Duplicate report ID")
    outputs = {FOLDER + r.code + ".md": r.render() for r in reports}
    rows = []
    for r in reports:
        if len(r.question.split()) > 15:
            raise ValueError(f"Digest question longer than 15 words: {r.code}")
        week = date.fromisoformat(r.day).isocalendar().week
        rows.append(
            [
                f"[{r.code}](r48/{r.code}.md)",
                f"{r.day[:4]}-W{week:02}",
                r.question,
                r.verdict,
                r.headline + " " + r.size,
                r.limit,
                r.status,
            ]
        )
    outputs[EXCHANGE + "HELD_RESULTS_DIGEST.md"] = (
        "# Held results digest\n\nMost recent study week first. Each study ID opens its seven-part report. "
        "A missing estimate or interval is shown explicitly. [Inventory and scope](HELD_RESULTS_INVENTORY.md) · [Ruling R48](RULING_R48.md)\n\n"
        + table(
            [
                "Report",
                "Week",
                "Question",
                "Verdict",
                "Headline, interval and size",
                "Limit",
                "Report status",
            ],
            rows,
        )
        + "\n"
    )
    inventory = []
    for r in reports:
        hold = (
            "The October release check kept the rehearsal local."
            if r.code == "CoAuthor-rehearsal"
            else "Public numerical tables already existed for this research source."
        )
        next_step = "Rebuilt from the linked aggregate. No inference is needed."
        if r.code.startswith("R39-"):
            hold = "Weekly source, coverage or scientific result filed under the November 29 registration."
            next_step = r.held
        elif r.code.startswith("R40-"):
            hold = "Round 40 source, coverage or scientific result under the December 3 registration."
            next_step = r.held
        elif r.code.startswith("R41-"):
            hold = "Registered December 5 source, constructed check or study result."
            next_step = r.held
        elif r.code.startswith("R42-"):
            hold = "Registered December 9 source, constructed check or study result."
            next_step = r.held
        elif r.code.startswith("R43-"):
            hold = "December 21 successor registration, including its reserved tests."
            next_step = r.held
        elif r.code.startswith("R44-"):
            hold = "December 22 successor registration, including its reserved tests."
            next_step = r.held
        elif r.code == "EV4":
            hold = "The feature handoff used dictionary hashes pending the corpus terms check."
            next_step = "All received statistical quantities are releasable. Source-owned dictionary arrays were outside the delivery."
        elif r.code.startswith("TP77-"):
            hold = "New Round 37 reader comparison."
            next_step = (
                "Report generated from the released paired counts and estimates."
            )
        elif r.code in ("TP66-long", "TP76", "TMP2-source", "TP23-base", "TP54"):
            hold, next_step = r.status, r.held
        files = " · ".join(f"[{Path(p).name}](../../{p})" for p in r.files if p != SEED)
        inventory.append(
            [
                f"[{r.code}](r48/{r.code}.md)",
                r.day,
                r.source_class,
                hold,
                files,
                next_step,
            ]
        )
    outputs[EXCHANGE + "HELD_RESULTS_INVENTORY.md"] = (
        "# Inventory of held engine results\n\nReviewed the engine returns from the current two-day packet back to the "
        "October native-adapter return, both public evidence ledgers, dated scoreboard, source terms and the original "
        "feature-table delivery. Each row identifies the saved source of the numbers. The dates identify the filing week. "
        "Full precision stays in the linked tables. [Digest](HELD_RESULTS_DIGEST.md) · [Effective ruling](RULING_R48.md)\n\n"
        + table(
            [
                "Report",
                "Date",
                "Class",
                "Earlier disposition",
                "Aggregate source",
                "Action or outstanding requirement",
            ],
            inventory,
        )
        + "\n\n## Other entries checked\n\n"
        + "- TP58/TMP1 delivered an invented-data rehearsal. The later real PANDORA source check is TMP2-source above. "
        "TP72/TMP3 is a producer rehearsal and conditional receiver job. Neither rehearsal supplies a human estimate. "
        "[TP58](result-sheets/TP58.md) · [TP72](result-sheets/TP72.md)\n"
        + "- TP13 missed its transfer tests. Proposed label rows stayed unmeasured. TP1c stopped at numerical gate b before cohort accuracy. "
        "TP16 B/C and TP22 lacked a qualified population policy. TP14 retained partial scores only. Their published observations stand. "
        "[Readers return](THEORY_RETURN_READERS.md) · [Scoreboard](../ENGINE_SCOREBOARD.md)\n"
        + "- The en/de bilingual recall releases in R29, sacredness in R35 and the newly located Hansard temporal labels have no engine "
        "estimate in the surveyed returns. Original ISEAR in TP44 and TP54 is a separate release. DreamBank has no engine card here. "
        "Talk-page CP1 has a stated CC BY-SA licence. Q33 scored all 391,294 messages, and TP79 reports the held-out comparison. [TP79](r48/TP79.md)\n"
        + "- TP59's personally supplied reference workbook was used to match feeling names. The engine computed no pooled human "
        "estimate or rater accuracy. Individual scores remain private. Its public, source-specific model estimates and intervals "
        "are already in the [TP59 numerical table](result-sheets/TP59-by-source.csv). Theory owns any pooling.\n"
        + "- C0/IM2 exported existing scores. It added no independent scientific estimate. The trained reader used by later studies "
        "does not change the source on which those studies were evaluated.\n"
        + "- Sounding Line maintains its own MIDUS, CANDOR, PANDORA and other sealed returns. No additional sealed invocation "
        "was used by this engine pass. A source-binding failure has no coarser analytical table available. "
        "[Receiver inventory](https://github.com/EmotiveAutomaton/sounding-line/blob/18708a8f11e17e33bcd8717a21e330a8257bb2cd/docs/exchange/HELD_RESULTS_INVENTORY.md)\n\n"
        + "## Release procedure\n\nRebuild with `python scripts/r48_reports.py` at every return. "
        "Register a newly released aggregate here before landing its card. Run `python scripts/r48_reports.py --check` before pushing. "
        "The outgoing-commit check compares every generated page and the digest to the released inputs, refuses unregistered files "
        "in the report directory, and accepts only the exact reviewed receiver release.\n\n"
        + "Sealed jobs register fine, coarse and pooled forms before analysis. Inside the seal, count distinct people in every "
        "cell and check the finest eligible form once with the installed gate. Ten or fewer people, person-keyed tables, extrema, "
        "raw text and weights stay sealed. A new populated receiver release must bind its table and native gate receipt before import. "
        "The current import accepts a header-only table. The receiver owns the three predeclared forms for TMP2 and TMP3. "
        "[Forms](https://github.com/EmotiveAutomaton/sounding-line/blob/18708a8f11e17e33bcd8717a21e330a8257bb2cd/docs/design/stage-15/week8/R48_SEALED_FORMS.md)\n\n"
        + "The retained MIDUS project notice excludes cells below ten and requires MIDUS citation and funding acknowledgment. "
        "The engine floor is eleven distinct people. CANDOR permits nonidentifying aggregate findings and credits BetterUp Labs and "
        "Reece et al. (2023), plus Cooney and Reece (2025) for NaturalTurn. PANDORA permits aggregate public findings only. "
        "The source is Gjurković et al. (2021). [Retained clauses, editions and credits]"
        "(https://github.com/EmotiveAutomaton/sounding-line/blob/18708a8f11e17e33bcd8717a21e330a8257bb2cd/docs/design/stage-15/R48_SOURCE_TERMS.md)\n"
    )
    if current:
        outputs[FOLDER + "R48-TP284-hold.md"] = dec29_hold(s)
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument(
        "--revision",
        help="Verify the outgoing Git commit, independently of the worktree",
    )
    args = parser.parse_args()
    if args.revision and (
        not args.check or not re.fullmatch(r"[a-f0-9]{40}", args.revision)
    ):
        parser.error("revision checks require --check and a full commit ID")
    s = Store(args.revision)
    wanted = build(s)
    extra = s.files(FOLDER) - wanted.keys() - dec29_inputs(s)
    if extra:
        raise SystemExit("Unregistered R48 output: " + ", ".join(sorted(extra)))
    for name, content in wanted.items():
        if args.check:
            if s.read(name).decode().replace("\r\n", "\n") != content:
                raise SystemExit(f"Output differs from released table: {name}")
        else:
            dest = ROOT / name
            dest.parent.mkdir(exist_ok=True)
            dest.write_text(content, encoding="utf8", newline="\n")
    print(
        f"{len(wanted) - 2} reports, inventory and digest {'verified' if args.check else 'written'}"
    )


if __name__ == "__main__":
    main()
