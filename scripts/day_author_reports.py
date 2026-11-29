"""R48 reports for final topic-held groups and dated channel repeat."""


def reports(store, Report, table, fmt, aggregate, valid):
    files = store.files(valid)
    stem = "readers-tp77-event-ratings"
    if aggregate(stem) in files:
        r = store.tables(stem)
        t = r["tables"]
        parts = {
            **{"B/W " + k: v for k, v in t["fields"].items()},
            "B/writer responsibility (previously filed)": t["B-writer"],
            "W/writer responsibility": t["W-writer"],
        }
        rows, counts = [], []
        for name, cell in parts.items():
            rows.append(
                [
                    name,
                    cell["submitted"],
                    cell["paired"],
                    cell["writers"],
                    cell["exactAgreement"],
                    cell["kappa"]["value"],
                    cell["kappa"]["interval"],
                    cell["rank"]["value"],
                    cell["rank"]["interval"],
                    cell.get("CW", "descriptive"),
                ]
            )
            counts.extend(
                [[name, i + 1, *line] for i, line in enumerate(cell["counts"])]
            )
        date = r["ledger"][-8:]
        yield Report(
            "TP77-event-ratings",
            f"{date[:4]}-{date[4:6]}-{date[6:]}",
            "Can W and B agree on event appraisals and recover writers’ self-rated responsibility?",
            "Each reader field has a registered agreement bar. No writer-agreement bar was specified.",
            "Crowd-enVENT, CC BY 4.0.",
            "6,600 events from 2,379 writers; 2,000 whole-writer resamples.",
            table(
                [
                    "Comparison",
                    "Reports",
                    "Paired",
                    "Writers",
                    "Exact agreement",
                    "Kappa",
                    "95% interval",
                    "Rank correlation",
                    "95% interval",
                    "CW",
                ],
                rows,
            )
            + "\n\n"
            + table(
                [
                    "Comparison",
                    "First rating",
                    "Second 1",
                    "Second 2",
                    "Second 3",
                    "Second 4",
                    "Second 5",
                ],
                counts,
            ),
            "Each B/W field uses its own unweighted kappa.",
            "The complete W ratings extend the previously filed 928-event prefix.",
            r["limit"],
            "Counts and aggregate estimates only.",
            [
                aggregate(stem),
                "docs/exchange/result-sheets/TP77-event-ratings.md",
                "scripts/day_event_agreement.py",
                "scripts/day_event_agreement_check.py",
            ],
        )
    stem = "readers-tp84-marks"
    if aggregate(stem) in files:
        r = store.tables(stem)
        panels = r["tables"]["panels"]
        rows = []
        for name, panel in panels.items():
            for outcome, y in panel.get("outcomes", {}).items():
                for need, cell in y["groups"].items():
                    rows.append(
                        [
                            name,
                            outcome,
                            need,
                            panel["leaders"][need],
                            y["validReports"],
                            panel["writers"],
                            cell["difference"],
                            cell["interval"],
                            cell.get("standardError"),
                            cell["validDraws"],
                        ]
                    )
        date = r["ledger"][-8:]
        yield Report(
            "TP84-marks",
            f"{date[:4]}-{date[4:6]}-{date[6:]}",
            "Which need has the strongest SADNESS reading on reports of loss?",
            "The curator predicted no difference. The thread predicted Belonging first.",
            "EmpatheticDialogues (CC BY-NC 4.0); Crowd-enVENT (CC BY 4.0).",
            "The source roster comprised 3,153 assigned chat loss situations and 550 assigned sadness events. The already-happened panel has its own roster. Paired reader coverage and each comparison's denominator appear in the tables.",
            table(
                [
                    "Panel",
                    "Outcome",
                    "Need",
                    "Leading reports",
                    "Outcome present",
                    "Writers",
                    "Difference (SD)",
                    "95% interval",
                    "Bootstrap SE",
                    "Defined draws",
                ],
                rows,
            )
            if rows
            else "Reader-mark comparison withheld.",
            panels.get("ed/assignedLoss/pooled", {}).get(
                "verdict", "Use the registered tag table."
            ),
            "Only the assigned-loss chat comparison can decide a lead. Event outcomes, the plain SADNESS reading and the additional roster are descriptive.",
            r["limit"],
            "Report-level readings and writer resamples stay private. Group differences are within assigned feeling word.",
            [
                aggregate(stem),
                "docs/exchange/result-sheets/TP84-marks.md",
                "scripts/day_loss_marks.py",
                "scripts/day_loss_need.py",
                "scripts/day_loss_need_check.py",
            ],
        )
    stem = "readers-tp82-marks"
    if aggregate(stem) in files:
        r = store.tables(stem)
        t = r["tables"]
        cells, contrasts = [], []
        for panel, part in t["panels"].items():
            for key, v in part["cells"].items():
                cells.append(
                    [
                        panel,
                        key,
                        v["named"],
                        v["value"],
                        v["interval"],
                        v["validDraws"],
                        v["adjusted"],
                        v["keyed"],
                    ]
                )
            for key, v in part["contrasts"].items():
                contrasts.append(
                    [
                        panel,
                        key,
                        v["value"],
                        v["interval"],
                        v["validDraws"],
                        v["pPositive"],
                        v["pNegative"],
                    ]
                )
        yield Report(
            "TP82-marks",
            r["ledger"][-8:][:4] + "-" + r["ledger"][-4:-2] + "-" + r["ledger"][-2:],
            "Which channel readings rise with the need named in a report?",
            "The curator predicted Competence for SEEKING and PRIDE. The thread predicted Respect for PRIDE, Belonging for SADNESS on losses and Body for FEAR, DISGUST and SHAME.",
            "EmpatheticDialogues (CC BY-NC 4.0) and Crowd-enVENT (CC BY 4.0).",
            "The registered rosters contain 24,850 chat situations and 6,600 recalled events. Each available estimate uses up to 2,000 whole-writer draws.",
            (
                table(
                    [
                        "Panel",
                        "Channel/need",
                        "Marked reports",
                        "Difference (SD)",
                        "Interval",
                        "Defined draws",
                        "Adjusted p",
                        "Keyed",
                    ],
                    cells,
                )
                + "\n\n"
                + table(
                    [
                        "Panel",
                        "Paired contrast",
                        "Difference",
                        "Interval",
                        "Defined draws",
                        "One-sided p, positive",
                        "One-sided p, negative",
                    ],
                    contrasts,
                )
            )
            if cells
            else "The final need-agreement tier withheld the comparison.",
            t["DX"],
            "The loss-restricted comparison has use tier "
            + t["lossTier"]
            + ". Highest qualifying needs are listed in the aggregate.",
            r["limit"],
            "Chat has ten eligible channels. SHAME is constant on events. Individual readings remain private.",
            [
                aggregate(stem),
                "docs/exchange/result-sheets/TP82-marks.md",
                "scripts/day_mark_cells.py",
                "scripts/day_mark_cells_check.py",
            ],
        )
    stem = "readers-g14r-event-coverage"
    if aggregate(stem) in files:
        r = store.tables(stem)
        yield Report(
            "G14r-coverage",
            r["date"],
            "How many recalled events received all eight appraisal ratings from W?",
            "The continuation registered the missing suffix of the original 6,600-event roster.",
            "Crowd-enVENT (CC BY 4.0).",
            f"{r['rows']:,} recalled events.",
            table(
                ["Stage", "Events", "Valid answers"],
                [
                    ["Original saved prefix", r["prefixRows"], r["prefixValid"]],
                    ["Continuation", r["suffixRows"], r["suffixValid"]],
                    ["Whole roster", r["rows"], r["valid"]],
                ],
            ),
            "complete",
            f"The original prefix and all {r['verifiedArtifacts']:,} continuation artifacts verified.",
            r["limit"],
            "Only counts and provenance hashes are released. Individual ratings and reports remain private.",
            [aggregate(stem), "scripts/day_g14_coverage.py"],
        )
    stem = "readers-tp88-discrimination"
    if aggregate(stem) in files:
        r = store.tables(stem)
        t = r["tables"]
        counts, scores = [], []
        for panel, needs in t["panels"].items():
            for need, row in needs.items():
                counts.append(
                    [
                        panel,
                        need,
                        row["named"],
                        row["eligible"],
                        row["pairs"],
                        ", ".join(row.get("highest", [])) or "—",
                        row.get("ownLeadsAbove"),
                    ]
                )
                for group, cell in row["scores"].items():
                    scores.append(
                        [panel, need, group, cell["auc"], cell["band"], cell["above"]]
                    )
        yield Report(
            "TP88-discrimination",
            "2026-11-28",
            "Can mapped tags distinguish reader B’s need within an assigned feeling word?",
            "The analyst predicted that Belonging, Respect and Body each lead their own row above the rotated band.",
            "EmpatheticDialogues (CC BY-NC 4.0) and Crowd-enVENT (CC BY 4.0).",
            "The registered source rosters contain 24,850 chat situations and 6,600 recalled events. Eligibility requires 200 named reports per source.",
            (
                table(
                    [
                        "Source",
                        "Need",
                        "Named",
                        "Eligible",
                        "Within-word pairs",
                        "Highest groups",
                        "Predicted group leads above band",
                    ],
                    counts,
                )
                + "\n\n"
                + table(
                    ["Source", "Need", "Score", "AUC", "Rotated band", "Above band"],
                    scores,
                )
            )
            if counts
            else "The B/W need gate withheld the discrimination comparison.",
            t["DX"],
            "Eligibility and interpretation follow the complete B/W need comparison.",
            r["limit"],
            "Only aggregate counts and comparisons are released. No report text or individual judgment is reproduced.",
            [
                aggregate(stem),
                "docs/exchange/result-sheets/TP88-discrimination.md",
                "scripts/day_need_discrimination.py",
                "scripts/day_need_discrimination_check.py",
            ],
        )
    stem = "readers-g16-need-coverage"
    if aggregate(stem) in files:
        r = store.tables(stem)
        panels = [
            [
                name,
                r["panels"][k]["rows"],
                r["panels"][k]["valid"],
                r["panels"][k]["invalid"],
            ]
            for k, name in (("ed", "Chat situations"), ("envent", "Recalled events"))
        ]
        yield Report(
            "G16-coverage",
            "2026-11-28",
            "How many registered reports received a valid need and change answer from W?",
            "The scoring job registered all reports in the original Q35 roster.",
            "EmpatheticDialogues (CC BY-NC 4.0) and Crowd-enVENT (CC BY 4.0).",
            f"{r['rows']:,} reports in the original B reader’s order.",
            table(["Source", "Reports", "Valid", "Invalid"], panels),
            "complete",
            f"{r['valid']:,} valid answers. All {r['verifiedArtifacts']:,} recorded artifacts passed verification.",
            "Validity measures answer format. TP88 measures whether B and W agreed on need and change.",
            "Only aggregate coverage is released. Report IDs, responses and ordinal-aligned marks stay private.",
            [aggregate(stem), "scripts/day_g16_coverage.py"],
        )
    stem = "readers-tp84-tag"
    if aggregate(stem) in files:
        r = store.tables(stem)
        label = {"ed": "Chat", "envent": "Recalled events"}
        rows = []
        census = []
        for k, panel in r["tables"].items():
            for g, count in panel["leaders"].items():
                census.append([label[k], g, count])
            for outcome, arm in panel["outcomes"].items():
                for g, cell in arm["groups"].items():
                    rows.append(
                        [
                            label[k],
                            outcome,
                            arm["validReports"],
                            g,
                            cell["difference"],
                            cell["interval"],
                            cell["validDraws"],
                        ]
                    )
        chat = r["tables"]["ed"]["outcomes"]["perpendicular"]["groups"]["N3"]
        rated = r["source"]["panels"]["envent"].get("intensityValid")
        yield Report(
            "TP84-tag",
            "2026-11-28",
            "Is SADNESS higher when a loss concerns Belonging?",
            "The curator predicted no group difference. The results thread predicted a Belonging lead.",
            "EmpatheticDialogues (CC BY-NC 4.0) and Crowd-enVENT (CC BY 4.0).",
            f"3,153 assigned-loss chat situations and 550 recalled sadness events. Valid writer intensity ratings: {rated if rated is not None else 'unavailable'}. Each source used 2,000 writer draws.",
            table(["Source", "Leader", "Reports"], census)
            + "\n\n"
            + table(
                [
                    "Source",
                    "Outcome",
                    "Eligible reports",
                    "Group",
                    "Difference (SD)",
                    "Interval",
                    "Defined draws",
                ],
                rows,
            ),
            "Chat tag form filed. The availability of the reader-mark route determines the final interpretation. Event comparisons are descriptive.",
            f"Chat’s residual SADNESS difference for Belonging versus other nonmixed reports was {fmt(chat['difference'])}, interval {fmt(chat['interval'])}.",
            r["limit"],
            "Only aggregate contrasts and counts are released. EmpatheticDialogues remains research-only.",
            [
                aggregate(stem),
                "docs/exchange/result-sheets/TP84-tag.md",
                "scripts/day_loss_need.py",
                "scripts/day_loss_need_check.py",
            ],
        )
    stem = "readers-tp82-blog"
    if aggregate(stem) in files:
        r = store.tables(stem)
        t = r["tables"]
        diff = t["savings/difference"]
        yield Report(
            "TP82-blog",
            "2026-11-28",
            "How do need tags and channels vary together within one writer’s blog?",
            "The curator expected savings to associate more closely with Respect than with order and serenity.",
            "Blog Authorship Corpus. Original Q20 need tags and nine channels, and Q21’s PRIDE supplement.",
            "372,842 opening occurrences from 5,426 blog writers. Each of the 2,000 draws resamples whole writers.",
            table(
                ["Within-writer cell", "Estimate", "Writer interval", "Defined draws"],
                [
                    [cell, v["r"], v["interval"], v["validDraws"]]
                    for cell, v in t.items()
                ],
            ),
            "Descriptive",
            f"The within-writer savings correlation with Respect minus its correlation with order and serenity was {fmt(diff['r'])}, interval {fmt(diff['interval'])}.",
            r["limit"],
            "Only aggregate associations leave the private opening roster.",
            [
                aggregate(stem),
                "docs/exchange/result-sheets/TP82-blog.md",
                "scripts/day_blog_keys.py",
                "scripts/day_blog_keys_check.py",
            ],
        )
    stem = "readers-tp82-short-tags"
    if aggregate(stem) in files:
        r = store.tables(stem)
        rows = []
        summary = []
        for key, source in (("ed", "Chat"), ("envent", "Recalled events")):
            data = r["tables"][key]
            for name, v in data.items():
                rows.append(
                    [
                        source,
                        name,
                        v["r"],
                        v["interval"],
                        v["validDraws"],
                        v["rot"]["band"],
                        v["rot"]["percentile"],
                        v["rot"]["validSets"],
                        v["iso"]["band"],
                        v["iso"]["percentile"],
                        v["iso"]["validSets"],
                    ]
                )
            savings = data["savings/difference"]
            summary.append(f"{source}: {fmt(savings['r'])} {fmt(savings['interval'])}.")
        yield Report(
            "TP82-short-tags",
            "2026-11-28",
            "Which channel readings correlate with the six need groups within feeling words?",
            "The curator expected savings to associate more with Respect than with order and serenity. The packet treats these comparisons as descriptive.",
            "EmpatheticDialogues situations (CC BY-NC 4.0) and enVENT recalled events. Original Q21 channel probabilities and fixed need-tag heads.",
            "24,850 chat situations from 810 writers and 6,600 events from 2,379 writers. Whole-writer intervals use 2,000 draws. Each orientation family uses 1,000 sets.",
            table(
                [
                    "Source",
                    "Cell",
                    "Estimate",
                    "Writer interval",
                    "Valid draws",
                    "Rotated band",
                    "Rotated percentile",
                    "Valid rotations",
                    "Isotropic band",
                    "Isotropic percentile",
                    "Valid isotropic sets",
                ],
                rows,
            ),
            "Descriptive",
            "Savings correlation with Respect minus its correlation with order and serenity. "
            + " ".join(summary),
            r["limit"],
            "Aggregate statistics only. Research-only handling applies to EmpatheticDialogues.",
            [
                aggregate(stem),
                "docs/exchange/result-sheets/TP82-short-tags.md",
                "scripts/day_keys_cells.py",
                "scripts/day_keys_cells_check.py",
            ],
        )
    stem = "readers-tp87-held-tables"
    if aggregate(stem) in files:
        r = store.tables(stem)
        t = r["tables"]
        rows = []
        comparisons = []
        for condition in ("full", "firstRemoved"):
            cell = t[condition]
            for group, v in cell["groups"].items():
                for family in ("rot", "iso"):
                    b = v[family]
                    rows.append(
                        [
                            condition,
                            group,
                            family,
                            v["trained"]["value"],
                            v["trained"]["interval"],
                            [b["lower"], b["upper"]],
                            b["percentile"],
                            b["marginAboveBand"]["value"],
                            b["marginAboveBand"]["interval"],
                            b["orientationP"],
                        ]
                    )
            for name, v in cell["excessComparisons"].items():
                comparisons.append(
                    [condition, name, v["value"], v["interval"], v["orientationP"]]
                )
        quantities = table(
            [
                "Panel",
                "Grouping",
                "Controls",
                "Statistic",
                "Author interval",
                "Control band",
                "Percentile",
                "Upper-band margin",
                "Margin interval",
                "Orientation p",
            ],
            rows,
        )
        quantities += "\n\n" + table(
            [
                "Panel",
                "Difference of standardized excess",
                "Difference",
                "Author interval",
                "Orientation p",
            ],
            comparisons,
        )
        quantities += "\n\n" + table(
            ["Panel", "Control", "Component floor", "Resampled interval"],
            [
                [key, fam, v["count"], v["resampleInterval"]]
                for key in ("full", "firstRemoved")
                for fam, v in t[key]["floors"].items()
            ],
        )
        quantities += "\n\n" + table(
            [
                "Dimension",
                "Anchor",
                "Half-to-half congruence",
                "Eligible",
                "Signed loadings of at least 0.40 in magnitude",
            ],
            [
                [
                    k,
                    c["anchor"],
                    c["halfCongruence"],
                    "yes" if c["keptForNaming"] else "no",
                    ", ".join(
                        f"{tag} ({c['loadings'][tag]:+.3f})" for tag in c["salient"]
                    )
                    or "none",
                ]
                for k, cc in t["components"]["components"].items()
                for c in cc
            ],
        )
        quantities += "\n\n" + table(
            [
                "Linear channel",
                "Comparison",
                "Anchor or group",
                "Spearman r",
                "Highest",
                "Share of wins",
            ],
            [
                [
                    ch,
                    kind,
                    tag,
                    v,
                    "yes" if tag in group["highest"] else "no",
                    group["winnerShare"][tag],
                ]
                for ch, g in t["channels"].items()
                for kind, group in g.items()
                for tag, v in group["correlations"].items()
            ],
        )
        v = t["full"]["groups"]["map"]["rot"]["marginAboveBand"]
        yield Report(
            "TP87-held-tables",
            "2026-11-28",
            "Which groups of tags recur after holding topics constant?",
            "The analyst predicted a positive map margin over the upper rotated band.",
            "Blog Authorship Corpus. TP80’s unplanted, 100-topic held-author outputs and the TP70 opening-length adjustment.",
            "5,426 authors, 372,842 opening occurrences. The grouping comparison used 100 paired author draws and 1,000 sets in each control family. Channel associations used 2,000 author draws.",
            quantities,
            t["verdict"],
            f"The map’s margin over the upper rotated band was {fmt(v['value'])}, with author interval {fmt(v['interval'])}.",
            r["limit"],
            "Aggregate groupings, loadings and correlations are reported. Author vectors and resampled records remain private.",
            [
                aggregate(stem),
                "docs/exchange/result-sheets/TP87-held.md",
                "scripts/day_group_held_summary.py",
                "scripts/day_group_held_summary_check.py",
            ],
        )
    stem = "readers-tp90"
    if aggregate(stem) in files:
        r = store.tables(stem)
        t = r["tables"]
        rows = []
        for name, reading in t["readings"].items():
            for family in ("rot", "iso"):
                ref = reading[family]
                rows.append(
                    [
                        name,
                        reading["r"],
                        reading["writerInterval"],
                        family,
                        [ref["low"], ref["high"]],
                        ref["trainedPercentile"],
                        ref["position"],
                    ]
                )
        median = t["readings"]["median"]
        yield Report(
            "TP90",
            "2026-11-28",
            "How repeatable are the ten channel readings between the two dated halves?",
            "The analyst predicted that median repeat would exceed its rotated reference band.",
            "Blog Authorship Corpus. Verified TP61 dated author means and the ten original linear heads.",
            "5,409 authors with both date halves, 2,000 paired author draws and 1,000 reference sets per family.",
            table(
                [
                    "Reading",
                    "Repeat r",
                    "Author interval",
                    "Controls",
                    "Control band",
                    "Percentile",
                    "Position",
                ],
                rows,
            ),
            t["verdict"],
            f"Median channel repeat was {fmt(median['r'])}. The rotated band was {fmt([median['rot']['low'], median['rot']['high']])}.",
            r["limit"],
            "The report contains aggregate correlations. Author profiles and weights remain private.",
            [
                aggregate(stem),
                "docs/exchange/result-sheets/TP90.md",
                "scripts/day_channel_repeat.py",
                "scripts/day_channel_repeat_check.py",
            ],
        )
