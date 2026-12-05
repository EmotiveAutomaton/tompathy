"""Render seven-part reports from released Round 40 aggregate packages."""

import json
from collections import Counter

from r48_reports import P_LIMIT, table

ROOT = "docs/exchange/r40/"
SOURCES = "EmpatheticDialogues chat situations (CC BY-NC), Crowd-enVENT recalled events (CC BY 4.0), and recalled Hippocorpus stories (held release, no licence stated)."


def f(n):
    return "—" if n is None else f"{n:.4f}"


def reports(store, report):
    for path in sorted(store.files(ROOT)):
        if "/results/" not in path or not path.endswith(".json"):
            continue
        package = json.loads(store.read(path))
        unit = package["unit"]
        r = package["aggregate"]
        code = "R39-Q24b" if unit == "Q24b-close" else "R40-" + unit
        date = package["pacificDate"]
        files = [path, "scripts/w39_leg40.py"]

        def emit(
            question,
            prediction,
            source,
            size,
            numbers,
            verdict,
            headline,
            limit,
            code=code,
            date=date,
            files=files,
        ):
            return report(
                code,
                date,
                question,
                prediction,
                source,
                size,
                numbers,
                verdict,
                headline,
                limit,
                P_LIMIT,
                files,
            )

        if unit in ("Q53", "G29", "Q54", "G30", "Q55", "G31", "Q59", "G34"):
            files.append("scripts/w39_leg40_gpu.py")
            labels = (
                ("ahead", "landed", "neither")
                if r["field"] == "timing"
                else ("hurting", "close", "none")
            )
            cols = [*labels, "invalid"]
            rows = [
                [name, *[value.get(k, 0) for k in cols]]
                for name, value in r["sourceCounts"].items()
            ]
            yield emit(
                f"Which {r['field']} answers did {unit} save on its registered roster?",
                "Complete the fixed cohort and retain invalid answers.",
                "Registered source panels in the queue.",
                f"{r['rows']:,} texts.",
                table(["Source", *cols], rows),
                "coverage",
                f"{r['valid']:,} valid and {r['rows'] - r['valid']:,} invalid answers.",
                "These are model judgments. The paired agreement and study effects require separate tests.",
            )
        elif unit == "G36":
            audit_file = ROOT + "block-04/g36-transcription.json"
            audit = json.loads(store.read(audit_file))
            if not audit["beforeFirstScore"] or audit["answerPin"] != r["answerPin"]:
                raise ValueError(
                    "Blind transcription is not bound to the original unscored reply"
                )
            files += [
                audit_file,
                "scripts/w39_leg40_gpu.py",
                "scripts/w39_leg40_blind.py",
            ]
            yield emit(
                "Did the workstation save the one blind sketch?",
                "One prompt and one reply.",
                "Packet’s blind sketch prompt.",
                "One call.",
                f"The first transcription captured {audit['originalCells']} entries. "
                f"The verified transcription captured {audit['explicitCells']} after reading the separate direction column. "
                f"Further model calls {audit['furtherModelCalls']}. Finish reason {r['finish']}.",
                "coverage",
                "One blind reply was saved.",
                "The packet excludes it from the primary verdict.",
            )
        elif unit == "TP128-lookahead":
            files.append("scripts/w39_leg40_lookahead.py")
            rows = []
            exclusions = []
            for name, panel in r["panels"].items():
                exclusions.append(f"{name} excluded {panel['excludedWriters']} of 500 writers. "
                                  f"{panel['incompleteOrOutsideOpenings']:,} openings lacked complete timing coverage.")
                for level, fitted in panel["fits"].items():
                    row = [name, level, panel["eligibleWriters"], panel["usedOpenings"]]
                    for metric in ("slope", "correlation"):
                        estimate = fitted[metric]
                        lo, hi = estimate["writer95"]
                        _, lower, _, upper, _ = estimate["controlQuantiles"]
                        row.extend([f"{f(estimate['worry'])} [{f(lo)}, {f(hi)}]", f"[{f(lower)}, {f(upper)}]"])
                    rows.append(row)
            yield emit(
                "Does an opening that looks ahead score higher on worry within the same writer?",
                "The within-writer slope is positive and above the matched random-head band.",
                "Blog Authorship Corpus. Q31 timing marks were joined to the saved Q20 worry and random-head scores by original post order and content hash.",
                f"500 writers and 10,000 openings with {r['distinctContents']:,} distinct contents. "
                f"Both readers had {r['pairedPrefix']:,} usable judgments on the first {r['signedPrefix']:,} sentences.",
                table(["Panel", "Comparison", "Writers", "Openings", "Worry slope [95%]", "Null slope band",
                       "Worry correlation [95%]", "Null correlation band"], rows) + "\n\n" + " ".join(exclusions)
                + " Each included writer contributed 20 openings. Slopes give worry units per unit of look-ahead share. "
                "The within-writer fit centers both measures by writer. The between-writer fit uses writer means. "
                "Intervals use 2,000 whole-writer resamples. Bands are the 2.5th and 97.5th percentiles across 19 Q20 random heads. "
                "The aggregate retains their individual slopes and correlations. Correlations compare across output scales.",
                "descriptive", "Both readers gave negative within-writer estimates. The full B slope was −.1704. "
                "The between-writer interval included zero.", r["limit"] + " Timing agreement was .5735 against the .60 confirmation rule.",
            )
        elif unit in ("TP131-tags-events", "TP131-tags-stories", "TP131-story-halves", "TP131-tags-reverse"):
            files.append("scripts/w39_leg40_matrix_variants.py")
            source = "EmpatheticDialogues chat situations (CC BY-NC) and Crowd-enVENT recalled events (CC BY 4.0)."
            panel, fit_label, test_label, kind = "chat-to-event", "Chat fit", "Event test", "event"
            comparisons = "Repeat all four original comparisons with the tag directions retained."
            if unit == "TP131-story-halves":
                files.append("scripts/w39_leg40_story_controls.py")
                source = "Recalled Hippocorpus stories (held release, no licence stated). The two original halves each contain 1,327 writers."
                panel, fit_label, test_label, kind = "writer-split story", "Fit", "Test", "story"
            elif unit == "TP131-tags-stories":
                source = "EmpatheticDialogues chat situations (CC BY-NC) and recalled Hippocorpus stories (held release, no licence stated)."
                panel, test_label, kind = "chat-to-story", "Story test", "story"
            elif unit == "TP131-tags-reverse":
                panel, fit_label, test_label = "event-to-chat", "Event fit", "Chat test"
                comparisons = "Repeat the original comparisons at their registered margins, including the stricter .0013 product margin."
            cells, rows, changes = r["cells"], [], 0
            for k, cell in cells.items():
                calls = cell["calls"]
                changed = [test for test, v in calls.items() if v["original"] != v["retained"]]
                changes += len(changed)
                rows.append([k, cell["nFit"], cell["nNew"], f(cell["skills"]["skill_ADD"]),
                             f(cell["skills"]["skill_PROD"]), f(cell["skills"]["skill_FREE"]),
                             ", ".join(f"{test} ({calls[test]['original']} → {calls[test]['retained']})" for test in changed) or "none"])
            n = sum(len(c["calls"]) for c in cells.values())
            yield emit(f"Which {panel} matrix verdicts change when tag directions are retained?",
                       comparisons, source,
                       f"{len(cells)} reader and channel fits with {n} verdict comparisons.",
                       table(["Direction/reader/channel" if unit == "TP131-story-halves" else "Reader/channel", fit_label, test_label, "Additive", "Product", "Free", "Changed verdicts"], rows)
                       + "\n\nSkills are held-out Spearman correlations. The aggregate gives the skills, intervals and individual verdicts. "
                       f"The independent additive control matched in {sum(c['controlPassed'] for c in cells.values())}/{len(cells)} fits.",
                       "descriptive" if r["checksPassed"] else "unchecked",
                       f"{changes} of {n} {kind} matrix verdicts changed when tag directions were retained.", r["limit"])
        elif unit == "TP128-direct-spread":
            files.extend(["scripts/w39_leg40_spread.py", "scripts/w39_worry_followup.py"])
            replay_path = path.split("/results/")[0] + "/spread-verification.json"
            replay = json.loads(store.read(replay_path))
            if replay["sourceReceiptPin"] != package["sourceReceiptPin"]:
                raise ValueError("The spread replay refers to different original estimates")
            files.append(replay_path)
            rows = [[k, v["writers"], v["excludedWriters"], f(v["estimate"]),
                     f"[{f(v['interval'][0])}, {f(v['interval'][1])}]", v["validDraws"],
                     f(replay["byReader"][k]["exactTies"])]
                    for k, v in r["tables"].items()]
            yield emit("Does spread across nine writer ratings track spread across the reader’s judgments?",
                       "Compare the nine named scales across people using separate reader B and W estimates.",
                       "Real World Worry Waves, CC BY 4.0. " + r["scope"],
                       f"{r['reports']:,} long and short reports from {r['writers']:,} writers before filtering.",
                       table(["Reader", "Writers", "Excluded", "Original Spearman", "Original 95% writer interval", "Valid resamples",
                              "Spearman with exact ties"], rows)
                       + "\n\nAn independent calculation ranked the integer numerator of the nine-scale variance. Floating-point standard deviations can separate mathematically equal spreads. Both implementations give the same estimates to three decimal places.",
                       "descriptive", f"The exact-tie estimates were {replay['byReader']['B']['exactTies']:.3f} for B and {replay['byReader']['W']['exactTies']:.3f} for W on the same {replay['commonWriters']} writers.", r["limit"])
        elif unit == "TP128-blog-plain":
            files.extend(["scripts/w39_leg40_blog_features.py", "scripts/w39_leg40_blog_slopes.py"])
            rows = []
            for ch, cell in r["tables"].items():
                gain = cell["heldout"].get("pooled_minus_group_slopes", {})
                dial = cell["dial"]
                rows.append([ch, cell["counts"]["n_heldout"], f(gain.get("d")), f(gain.get("d_lo")),
                             f(gain.get("d_hi")), cell["pooledVerdict"]["verdict"], dial.get("n", 0),
                             f(dial.get("repeat_sb")), f(dial.get("sb_lo")), f(dial.get("sb_hi")),
                             cell["dialVerdict"]["verdict"]])
            yield emit("Do blog authors' feature slopes predict their held-out openings?",
                       "The pooled personal slopes do not beat group slopes and no dial repeats at .5.",
                       "Blog Authorship Corpus, saved B feature ratings and frozen channel heads.",
                       f"{r['rows']:,} openings from {r['authors']:,} authors. Each author supplied at least 100 valid readings.",
                       table(["Channel", "Held-out writers", "Gain", "Lower", "Upper", "Pooled verdict", "Repeat writers",
                              "Corrected repeat", "Lower", "Upper", "Dial verdict"], rows),
                       "unadjusted component", "These are the original-head estimates before topic adjustment and rotation.",
                       r["limit"])
        elif unit == "TP128-blog-intake":
            files.append("scripts/w39_leg40_blog_features.py")
            c = r["counts"]
            yield emit("How many blog authors supplied at least 100 valid feature readings?",
                       "Bind all four saved segments to the original author and opening order before counting.",
                       "Blog Authorship Corpus. The saved reader B feature answers are used in place.",
                       f"{c['authors']:,} authors with {c['rows']:,} opening records.",
                       table(["Coverage", "Count"], [[k,v] for k,v in c.items()]),
                       "coverage", f"{c['eligibleAuthors']:,} authors supplied at least 100 valid openings.", r["limit"])
        elif unit in ("TP132-sketch","TP132-story-sketch"):
            files.append("scripts/w39_leg40_matrix_variants.py")
            if unit == "TP132-story-sketch":
                files.append("scripts/w39_leg40_story_controls.py")
            rows = [[k, test, *[words.get(word, 0) for word in ("met", "missed", "undecided", "void")]]
                    for k, calls in r["rows"].items() for test, words in calls.items()]
            yield emit("How often does the sign sketch clear its original tests after shuffling?",
                       "Repeat the identical comparison for every source and reader call originally met.",
                       "Recalled Hippocorpus stories (held release, no licence stated)." if unit == "TP132-story-sketch"
                       else "EmpatheticDialogues (CC BY-NC) and Crowd-enVENT (CC BY 4.0).",
                       f"{len(rows)} initially met comparisons and 200 within-source shuffles per comparison.",
                       table(["Panel and reader", "Original test", "Met", "Missed", "Undecided", "Void"], rows),
                       "descriptive", f"{sum(v[2] for v in rows)} of {200*len(rows)} shuffled comparisons cleared their original rule.",
                       r["limit"])
        elif unit == "TP123-retell":
            files.append("scripts/w39_leg40_retell.py")
            rows = r["rows"]
            fear = rows["FEAR"]["delta"]
            others = [v["delta"] for k, v in rows.items() if k != "FEAR"]
            location = (
                "inside"
                if min(others) <= fear <= max(others)
                else "above"
                if fear > max(others)
                else "below"
            )
            yield emit(
                "How did channel readings change when the same writer retold the same event?",
                "Compare FEAR’s change with the range of changes across the other active channels.",
                "Hippocorpus V3, recalled-only and retold-only staged releases. No file-specific licence stated.",
                f"{r['paired']:,} matched same-writer pairs from {r['writers']:,} writers. {r['distinctWriterExcluded']} additional unambiguous pairs lacked a verified common writer.",
                table(
                    [
                        "Channel",
                        "First telling",
                        "Retelling",
                        "Retelling minus first",
                        "95% writer interval",
                    ],
                    [
                        [
                            k,
                            f(v["first"]),
                            f(v["second"]),
                            f(v["delta"]),
                            f"[{f(v['lo'])}, {f(v['hi'])}]",
                        ]
                        for k, v in rows.items()
                    ],
                )
                + f"\n\nEach telling contributes its mean sentence reading. Intervals use {r['writerDraws']:,} whole-writer resamples. Inactive channels: "
                + (", ".join(r["inactive"]) or "none")
                + ".",
                "descriptive",
                f"FEAR changed by {f(fear)}, {location} the other channels’ range of {f(min(others))} to {f(max(others))}.",
                r["limit"],
            )
        elif unit in ("TP131-topics", "TP131-matrix"):
            files.append("scripts/w39_leg40_sensitivity.py")
            rows = [
                [parent, *v[:-1], "yes" if v[-1] else "no"]
                for parent, group in r["rows"].items()
                for v in group
            ]
            changed = sum(row[-1] == "yes" for row in rows)
            yield emit(
                "Which saved topic comparisons change when the topic count or the reader changes?"
                if unit == "TP131-topics"
                else "Which matrix and sketch calls change between B, W and their agreed marks?",
                "Vary one choice at a time against its recorded comparison and report every tested endpoint.",
                "Worry Waves, CoSoWELL and foundational need-support writing."
                if unit == "TP131-topics"
                else SOURCES,
                f"{len(rows)} comparisons from {len(r['parents'])} source-specific parent tables.",
                table(
                    [
                        "Parent",
                        "Primary fit",
                        "Variant fit",
                        "Test",
                        "Target",
                        "Primary call",
                        "Variant call",
                        "Changed",
                    ],
                    rows,
                ),
                "sensitivity",
                f"{changed} of {len(rows)} comparisons changed their call. {r['scope']}",
                r["limit"],
            )
        elif unit == "TP134-reverse":
            files.append("scripts/w39_leg40_reverse.py")
            table_rows = []
            for key, v in r["tables"].items():
                for test, pair in v["verdicts"].items():
                    table_rows.append(
                        [
                            key,
                            test,
                            pair["forward"],
                            pair["reverse"],
                            "yes" if pair["bothMet"] else "no",
                            v["smallerMargin"] if test == "prod_about_as_well" else "—",
                        ]
                    )
            yield emit(
                "Which fitted matrix comparisons hold when events train the model that scores chat?",
                "Compare calls in both directions. Keep the original judgment signs fixed for the separate sketch.",
                "Crowd-enVENT recalled events (CC BY 4.0) and EmpatheticDialogues chat (CC BY-NC).",
                f"{len(r['tables'])} channel–reader cells and {len(table_rows)} directional comparisons.",
                table(
                    [
                        "Cell",
                        "Test",
                        "Chat to events",
                        "Events to chat",
                        "Both met",
                        "Stricter chat margin",
                    ],
                    table_rows,
                )
                + "\n\n"
                + table(
                    ["Events to chat", "Free minus product [95% writer interval]", "Product parameters", "Free parameters"],
                    [
                        [key, f"{f(v.get('diff_FREE_PROD'))} [{f(v.get('diff_FREE_PROD_lo'))}, {f(v.get('diff_FREE_PROD_hi'))}]",
                         v.get("n_numbers_PROD"), v.get("n_numbers_FREE")]
                        for key, v in r["tables"].items()
                    ],
                )
                + "\n\n"
                + table(
                    ["Reader", "Sketch check", "Chat", "Events"],
                    [
                        [role, kind, v["chat"], v["events"]]
                        for role, group in r["sketch"].items()
                        for kind, v in group.items()
                    ],
                ),
                "directional sensitivity",
                f"{sum(row[4] == 'yes' for row in table_rows)} checks met in both directions. "
                + r["scope"],
                r["limit"],
            )
        elif unit == "TP134-stories":
            files.append("scripts/w39_leg40_reverse.py")
            rows, agreements = [], Counter()
            for key, pair in r["matrix"].items():
                for test, call in pair["AtoB"]["calls"].items():
                    if call == pair["BtoA"]["calls"][test] == "met":
                        agreements[test] += 1
                for direction, cell in pair.items():
                    interval = (
                        f"{f(cell.get('diff_FREE_PROD'))} "
                        f"[{f(cell.get('diff_FREE_PROD_lo'))}, {f(cell.get('diff_FREE_PROD_hi'))}]"
                    )
                    rows.append([
                        key, direction, cell.get("n_new"), cell.get("n_numbers_PROD"),
                        cell.get("n_numbers_FREE"), interval,
                        *[cell["calls"][k] for k in sorted(cell["calls"])],
                    ])
            kinds = sorted(next(iter(r["matrix"].values()))["AtoB"]["calls"])
            yield emit(
                "Which matrix comparisons repeat when the two writer groups exchange fitting and test roles?",
                "Test both directions on disjoint writers. Evaluate the fixed sign sketch once on the pooled sample.",
                "Hippocorpus recalled stories, held release. The source states no dataset licence.",
                f"{r['counts']['sentences']:,} marked sentences from {r['counts']['writers']:,} writers. "
                f"Groups A and B have {r['writersA']:,} and {r['writersB']:,} writers.",
                table(["Reader/channel", "Direction", "Test rows", "Product parameters", "Free parameters",
                       "Free minus product [95% writer interval]", *kinds], rows)
                + "\n\n" + table(["Sketch", "Writers", "Cells", "Sign agreement", "Above shuffles", "Above within-valence shuffles"],
                    [[role, v["writers"], v["cells"], f(v["share"]), v["calls"]["sketch_beats_shuffles"],
                      v["calls"]["sketch_beats_within_valence"]] for role, v in r["sketch"].items()]),
                "directional sensitivity",
                f"{sum(agreements.values())} of {len(r['matrix']) * len(kinds)} comparisons met in both directions. "
                + " ".join(f"{k} met both ways in {agreements[k]} cells." for k in kinds),
                r["limit"],
            )
        elif unit in ("TP132-matrix-events", "TP132-matrix-stories", "TP132-matrix-reverse", "TP132-story-atob", "TP132-story-btoa",
                       "TP132-tags-events", "TP132-tags-stories", "TP132-tags-reverse",
                       "TP132-tag-halves-atob", "TP132-tag-halves-btoa"):
            story = unit.endswith("-stories")
            tag_halves = unit.startswith("TP132-tag-halves-")
            halves = unit.startswith("TP132-story-") or tag_halves
            if halves:
                files.append("scripts/w39_leg40_story_controls.py")
            files.append("scripts/w39_leg40_matrix_shuffles.py")
            rows = [
                [cell, test, *[calls.get(word, 0) for word in ("met", "missed", "undecided", "void")]]
                for cell, kinds in r["rows"].items()
                for test, calls in kinds.items()
            ]
            yield emit(
                (f"How often do shuffled tag-retained story fits pass from {unit[-4].upper()} to {unit[-1].upper()}?" if tag_halves
                 else f"How often do shuffled story comparisons pass from half {unit[-4].upper()} to half {unit[-1].upper()}?" if halves
                 else "How often do tag-retained chat-to-story comparisons pass after shuffling?" if unit == "TP132-tags-stories"
                 else f"How often do the tag-retained {'event-to-chat' if unit.endswith('-reverse') else 'chat-to-event'} comparisons survive shuffling?" if unit.startswith("TP132-tags-")
                 else "How often do the successful event-to-chat matrix comparisons survive shuffling?" if unit.endswith("-reverse")
                 else f"How often do the successful chat-to-{'stories' if story else 'events'} matrix comparisons meet their original rules after shuffling?"),
                "Refit each eligible comparison after 200 independent within-source permutations of the criterion.",
                "Recalled Hippocorpus stories (held release, no licence stated). Both directions reuse the same 200 pairs of within-half shuffles." if halves else "EmpatheticDialogues chat situations (CC BY-NC) and " + ("recalled Hippocorpus stories (held release, no licence stated)." if story else "Crowd-enVENT recalled events (CC BY 4.0)."),
                f"{len(rows)} original successful comparisons. Each has {r['draws']} shuffled fits.",
                table(["Reader/channel", "Comparison", "Met", "Missed", "Undecided", "Void"], rows),
                "shuffle control", r["scope"], r["limit"],
            )
        elif unit == "TP132-competence":
            files.append("scripts/w39_leg40_competence.py")
            rows = [[k,v["finite"],v["writers"],*[v["counts"].get(word,0) for word in ("met","missed","undecided","void")]] for k,v in r["rows"].items()]
            yield emit("How often does the fixed Competence reading clear its test after shuffling ratings?",
                       "Compare the held-out score to its matched rotations using the original writer interval and threshold.",
                       "Foundational Tests of the Need-Support Model (CC0) and Crowd-enVENT (CC BY 4.0).",
                       "Two held-out endpoints and 200 shuffles per endpoint.",
                       table(["Criterion","Available","Writers","Met","Missed","Undecided","Void"],rows),
                       "shuffle control", f"{sum(v[3] for v in rows)} of 400 shuffled comparisons met the rule.",r["limit"])
        elif unit == "TP132-partner":
            files.append("scripts/w39_leg40_partner.py")
            yield emit(
                "How often does the partner-liking comparison clear its bar after shuffling the criterion?",
                "Repeat the identical positive-direction test for each reading that met the original comparison.",
                "CaSiNo, Chawla et al. (2021), CC BY 4.0. Each shuffle assigns whole pairs of liking residuals to other dialogue slots.",
                f"{r['dialogues']:,} dialogues, two roles per dialogue.",
                table(
                    [
                        "Reading",
                        "Observed correlation",
                        "Shuffles",
                        "Met",
                        "Missed",
                        "Undecided",
                        "Void",
                    ],
                    [
                        [
                            k,
                            f(v["primary"]["own"]),
                            v["draws"],
                            v["met"],
                            v["missed"],
                            v["undecided"],
                            v["void"],
                        ]
                        for k, v in r["rows"].items()
                    ],
                ),
                "criterion shuffle",
                " ".join(
                    f"{k} cleared the original rule on {v['met']} of {v['draws']} shuffles."
                    for k, v in r["rows"].items()
                ),
                r["limit"],
            )
        elif unit.startswith("TP133-"):
            files.append("scripts/w39_leg40_topic_atlas.py")
            profiles = []
            ties = []
            for entry in r["rows"]:
                for who, v in entry["profiles"].items():
                    profiles.append(
                        [
                            entry["fold"],
                            entry["topic"],
                            who,
                            entry["train"],
                            v["marked"],
                            *map(f, v["balance"]),
                        ]
                    )
                ties.append(
                    [
                        entry["fold"],
                        entry["topic"],
                        entry["heldTexts"],
                        *[
                            f"{f(entry['scores'][s][1])} ({entry['scores'][s][0]})"
                            for s in r["scoreNames"]
                        ],
                    ]
                )
            yield emit(
                "How do topics differ in their need profiles and their associations with writer ratings?",
                "Report all cells and count them. Each fold defines its own topics using training writers.",
                r["source"]
                + ". Reader B and W profiles use gain minus loss, as in TP118.",
                f"{r['texts']:,} texts and {r['writers']:,} writers, five folds with {r['topicCount']} topics each.",
                table(
                    [
                        "Fold",
                        "Topic",
                        "Reader",
                        "Training texts",
                        "Valid marks",
                        *r["levels"],
                    ],
                    profiles,
                )
                + "\n\nHeld-out rows give Spearman correlation and the available writer count in parentheses.\n\n"
                + table(["Fold", "Topic", "Held-out texts", *r["scoreNames"]], ties),
                "descriptive",
                f"{r['profileCells']:,} need-profile cells and {r['finiteScoreCells']:,} finite correlations in {r['scoreCells']:,} topic–rating cells. "
                + (
                    "Every fold reproduced its parent’s training-topic counts."
                    if r["trainingSizesMatch"]
                    else "Training-topic counts differed from the parent replay."
                ),
                r["limit"],
            )
        elif unit == "TP123-timing":
            files.append("scripts/w39_leg40_timing_cells.py")
            rows = []
            for src, cells in r["tables"].items():
                for ch, cell in cells.items():
                    v = cell["result"]
                    rows.append(
                        [
                            src,
                            ch,
                            v["n_a"],
                            v["n_b"],
                            f(v["strat"]),
                            f"[{f(v['strat_lo'])}, {f(v['strat_hi'])}]",
                            f"[{f(v['band_lo'])}, {f(v['band_hi'])}]",
                            cell["call"],
                        ]
                    )
            diff = r["differences"]
            ci = r["fearInterval"]
            line = f"The live-minus-recall FEAR difference was {f(diff.get('FEAR'))} SD"
            if ci is not None:
                line += f" [{f(ci[0])}, {f(ci[1])}]"
            line += f". Agreement between the two timing methods was κ = {f(r['bridgeKappa'])}."
            yield emit(
                "Does FEAR read higher before an event in live worry writing than in recall?",
                "The curator predicted a positive ahead-minus-landed contrast in Worry Waves, a nonpositive one in recall and a positive difference.",
                "Worry Waves and Crowd-enVENT. Reader B supplied need and direction. Timing required agreement within each source. Worry Waves also matched text type.",
                " and ".join(
                    f"{v['rows']:,} {k} texts from {v['writers']:,} writers"
                    for k, v in r["counts"].items()
                )
                + ". SHAME has no active recalled-event head.",
                table(
                    [
                        "Source",
                        "Channel",
                        "Ahead matched",
                        "Landed matched",
                        "Difference (SD)",
                        "95% writer interval",
                        "200 rotations",
                        "Higher",
                    ],
                    rows,
                )
                + "\n\n"
                + table(
                    ["Channel", "Live minus recall (SD)"],
                    [[k, f(v)] for k, v in diff.items()],
                )
                + f"\n\n{line} The difference interval uses {r['independentWriterDraws']:,} independent whole-writer resamples across sources. The other channels span {f(r['otherRange'][0])} to {f(r['otherRange'][1])} SD.",
                "descriptive" if r["crossSourceDescriptive"] else "source-specific",
                line,
                r["limit"],
            )
        elif unit in ("TP125-chat-acceptance", "TP125-chat-loss"):
            files.append("scripts/w39_leg40_chat.py")
            counts = table(
                ["Situation label", "Texts"],
                [[k, v] for k, v in r["labelCounts"].items()],
            )
            if unit.endswith("loss"):
                nums = table(
                    [
                        "Situation labels",
                        "Total",
                        "Readers agree",
                        "Named loss",
                        "Share",
                    ],
                    [
                        [k, v["available"], v["agreed"], v["named"], f(v["share"])]
                        for k, v in r["tables"].items()
                    ],
                )
                main = (
                    "Named loss was less frequent for grateful or sentimental situations than for sad or devastated ones."
                    if r["tables"]["gratefulOrSentimental"]["share"]
                    < r["tables"]["sadOrDevastated"]["share"]
                    else "The named-loss shares are filed for both groups."
                )
                question = "How often do both readers see a named loss in each group?"
            else:
                v = r["result"]
                nums = table(
                    [
                        "Grateful or sentimental",
                        "Other positive",
                        "Difference (SD)",
                        "95% writer interval",
                        "200 rotations",
                        "Higher",
                    ],
                    [
                        [
                            v["n_a"],
                            v["n_b"],
                            f(v["strat"]),
                            f"[{f(v['strat_lo'])}, {f(v['strat_hi'])}]",
                            f"[{f(v['band_lo'])}, {f(v['band_hi'])}]",
                            r["call"],
                        ]
                    ],
                )
                nums += f"\n\nThe maximum absolute error against all 19 saved tag probabilities was {r['maxTagError']:.8f}. The comparison labels were {', '.join(r['otherPositive'])}."
                question = "Do grateful or sentimental situations read higher on acceptance than the other positive labels?"
                main = f"The acceptance difference was {f(v['strat'])} SD. The rotated-head comparison was {r['call']}."
            yield emit(
                question,
                "Descriptive companion to the scored caring–sadness comparison.",
                "EmpatheticDialogues (CC BY-NC).",
                f"{r['texts']:,} situations from {r['writers']:,} writers.",
                counts + "\n\n" + nums,
                "descriptive",
                main,
                "The labels describe a choice among the supplied situation words. Neither measure asks whether the writer cried.",
            )
        elif unit == "TP123-bridge":
            files.append("scripts/w39_leg40_timing.py")
            rows = [
                [k, v["pairs"], f(v["kappa"]), str(v["matrix"])]
                for k, v in r["tables"].items()
            ]
            c, main = r["counts"], r["tables"]["agreed"]
            yield emit(
                "How often do the two timing methods agree on the pilot?",
                "Cross-source comparisons are descriptive below κ = .60.",
                "Worry Waves, EmpatheticDialogues and Crowd-enVENT; pilot timing compared on the latter two.",
                f"{c['pilot']:,} pilot texts. Two readers agreed on the new field for {c['newTimingAgreedPilot']:,} and on the old field for {c['oldTimingAgreedPilot']:,}.",
                table(
                    [
                        "Timing pair",
                        "Usable",
                        "Kappa",
                        "Old rows × new columns (neither, ahead, landed)",
                    ],
                    rows,
                ),
                "descriptive only" if r["crossSourceDescriptive"] else "bridge met",
                f"The primary agreement was {f(main['kappa'])} on {main['pairs']:,} texts. The new readers agreed on {c['newTimingAgreedWaves']:,} of {c['waves']:,} Worry Waves texts.",
                r["rule"],
            )
        elif unit == "TP123-retold-intake":
            files.append("scripts/w39_leg40_sources.py")
            yield emit(
                "How many recalled and retold stories can be matched by their released pair key?",
                "Bind the staged retellings to the authorized recalled-only input.",
                "Hippocorpus V3 staged retold-only and recalled-only subsets; file-specific licence unstated.",
                f"{r['recalled']:,} recalled and {r['retold']:,} retold rows.",
                f"{r['sharedKeys']:,} shared keys. {r['oneToOneKeys']:,} allow an unambiguous one-to-one comparison. {r['ambiguousSharedKeys']} shared key has multiple rows.",
                "source bound" if r["checked"] else "unchecked",
                f"The manifest's {r['markerPairCount']:,} matched keys can be checked against the supplied pair field.",
                "Only unambiguous pairs are available for the initial comparison. This table measures source coverage.",
            )
        elif unit == "TP127-followup":
            files.append("scripts/w39_leg40_award_followup.py")
            rows = []
            for ctl, model in r["rageFits"].items():
                beta, ci = model["logOddsCoefficients"], model["interval95"]
                rows.append([ctl, model["pairs"], f(beta[0]) if beta else "unidentified",
                             f(beta[2]) if beta else "unidentified",
                             f(ci[2][0]) + " to " + f(ci[2][1]) if ci else "unavailable",
                             f(model.get("secondBuildMaxAbsoluteDifference"))])
            c = r["coverage"]
            yield emit(
                "Does hostility predict fewer awards, and does PRIDE follow rarer awards?",
                "Lower award odds with higher RAGE. A negative prior-rate slope for PRIDE below the within-thread shuffle band.",
                "Winning Arguments. The registered channel heads supplied the RAGE and PRIDE readings.",
                f"{c['awards']} confirmed awards. {c['usable']} usable follow-ups, {c['uniqueFollowups']} distinct later comments. "
                f"{c.get('zeroEarlierComments', 0)} index comments had zero earlier exposure and {c.get('noEligibleLaterComment', 0)} had no eligible later comment. These counts can overlap.",
                table(["Control", "Pairs", "Earlier award log odds", "RAGE log odds", "RAGE 95% interval", "Second-build difference"], rows)
                + "\n\n" + table(["Control", "Rows", "Threads", "Permutable threads", "Permutable rows", "Rate slope", "Shuffle band", "Negative and below"],
                                    [[k, v["rows"], v.get("threads", 0), v.get("permutableThreads", 0), v.get("permutableRows", 0),
                                      f(v["slope"]), " to ".join(map(f, v["shuffled95"])) if v["shuffled95"] else "unavailable", v["belowBand"]]
                                     for k, v in r["surprise"].items()]),
                "matched and within-thread descriptions",
                " ".join(
                    f"With {k} as control, the post-award PRIDE slope was {f(v['slope'])}. "
                    + ("It fell below the shuffle band in the predicted direction." if v["belowBand"] is True
                       else "It did not clear the directional shuffle rule." if v["belowBand"] is False
                       else "The directional shuffle comparison was unavailable.")
                    for k, v in r["surprise"].items()
                ) + " " + r["scope"],
                r["pairedDistances"] + " " + r["limit"],
            )
        elif unit == "TP127-primary":
            files.append("scripts/w39_leg40_arguments.py")
            gate = r["agreement"]
            rows = []
            for control, model in r["fits"].items():
                beta, ci = model["logOddsCoefficients"], model["interval95"]
                rows.append([control, model["pairs"], model["threads"],
                             f(beta[0]) if beta else "unidentified",
                             f(ci[0][0]) + " to " + f(ci[0][1]) if ci else "unavailable",
                             f(beta[1]) if beta else "unidentified",
                             model["finiteDraws"], f(model.get("secondBuildMaxAbsoluteDifference"))])
            yield emit(
                "Do blind readers agree, and do earlier awards predict another award?",
                "Reader agreement must reach κ .60 to control for blind quality. The registered standing prediction is a positive slope.",
                "Staged Winning Arguments release, direct replies to the same original post.",
                f"{r['comments']} comments in {r['pairs']} pairs. Reader B supplied {gate['validB']} valid scores and reader W supplied {gate['validW']}.",
                f"Common valid scores {gate['commonValid']}. Medians B/W {f(gate['medianB'])}/{f(gate['medianW'])}. "
                f"Low/high counts (B rows, W columns) {gate['tableLowHigh']}. Cohen’s κ {f(gate['kappa'])}.\n\n"
                + table(["Control", "Pairs", "Threads", "Earlier award log odds", "95% thread interval", "Control log odds", "Finite draws", "Second-build difference"], rows),
                "blind quality control qualified" if gate["qualified"] else "descriptive length control",
                f"The readers shared {gate['commonValid']} valid ratings. Agreement was κ = {f(gate['kappa'])}. "
                + " ".join(f"The earlier-award log-odds slope with {k} as control was {f(v['logOddsCoefficients'][0])}."
                           for k, v in r["fits"].items() if v["logOddsCoefficients"])
                + " " + r["scope"], r["limit"],
            )
        elif unit == "TP127-intake":
            files.append("scripts/w39_leg40_sources.py")
            c = r["counts"]
            yield emit(
                "Does the staged Winning Arguments release supply dated comments and outcome labels?",
                "A matched reader roster requires attributable earlier awards.",
                "Winning Arguments, staged ConvoKit release.",
                f"{c['utterances']:,} utterances in {r['threads']:,} threads.",
                f"{c['directReplies']:,} direct replies. {c['attributableDatedUtterances']:,} attributable dated utterances from {r['datedAuthors']:,} authors.\n\n"
                + table(
                    ["Released success field", "Rows"],
                    sorted(r["successFieldCounts"].items()),
                ),
                "source bound; award history pending",
                "The release is bound. Individual award history still requires verification.",
                r["limit"],
            )
        elif unit in ("TP127-awards", "TP127-prior"):
            files.append("scripts/w39_leg40_awards.py")
            c = r["counts"]
            size = f"{c['datedDistinctAwards']:,} distinct dated personal awards to {c['recipientsWithDatedAwards']:,} people."
            if r["qualified"]:
                size += f" The selected sample has {r['pairs']:,} matched pairs in {r['threads']:,} threads."
                detail = f"{r['withPrior']:,} of {r['comments']:,} sampled comments were by someone with an earlier recorded award. One explicitly named community was excluded from personal award histories."
            else:
                detail = f"{c['unresolvedRecipients']} notice still needed its recipient type checked."
            yield emit(
                "Can the release identify a writer’s earlier awards before the argument being rated?",
                "Match awarded direct replies with unawarded replies in the same thread before exposing any text to a reader.",
                "Winning Arguments, staged ConvoKit release. Personal award dates come from affirmative DeltaBot notices.",
                size,
                table(["Source check", "Count"], list(c.items())) + "\n\n" + detail,
                "roster qualified" if r["qualified"] else "source check incomplete",
                r["reason"],
                r["scope"]
                + " Earlier awards outside the observed release are unknown.",
            )
        elif unit in ("Q56", "G32"):
            files.extend(["scripts/w39_leg40_gpu.py", "scripts/w39_rate.py"])
            role = "B" if unit == "Q56" else "W"
            yield emit(
                f"How many blind argument-strength ratings did reader {role} supply?",
                "Rate reasoning and support on the fixed integer scale from one to seven.",
                "Winning Arguments, staged ConvoKit release. Readers received only an opaque ID and comment text.",
                f"{r['rows']:,} comments in the registered within-thread sample.",
                table(
                    ["Rating", "Responses"],
                    [
                        [k, r["responseCounts"].get(k, 0)]
                        for k in [*map(str, range(1, 8)), "invalid"]
                    ],
                ),
                "coverage",
                f"Reader {role} supplied {r['valid']:,} valid ratings in {r['rows']:,} attempts.",
                "Coverage alone does not establish reader agreement or an effect of prior awards.",
            )
        elif unit == "TP126-source":
            files.append("scripts/w39_leg40_sources.py")
            c = r["counts"]
            yield emit(
                "Which talk-page representations from TP108 are available for the rotations?",
                "Reuse existing vectors wherever they match the trained tag encoder.",
                "ConvoKit Wikipedia talk corpus (CC BY-SA 4.0).",
                f"{c['messages']:,} messages from {c['speakers']:,} speakers in {c['conversations']:,} conversations.",
                f"Original base width {r['baseWidth']}. Saved tags {r['tagCount']}. Frozen batches {r['batches']:,}. Complete tag-encoder vectors available: {r['completeTagEncoderVectors']}.",
                "source bound" if r["checked"] else "unchecked",
                "The original messages are readable. Q61 is eligible for the missing tag-encoder vectors.",
                "The previously retained base and the trained tag encoder use different weights.",
            )
        elif unit in ("Q61", "Q62"):
            files.append("scripts/w39_leg40_vectors.py")
            if unit == "Q62":
                source, unit_size = (
                    "CaSiNo, Chawla et al. (2021), CC BY 4.0.",
                    f"{r['participants']:,} participants in {r['dialogues']:,} dialogues.",
                )
                number = f"{r['rows']:,} ordinary turns. All {r['batchesVerified']} batch hashes, role pairs and finite feature arrays verified."
            else:
                source, unit_size = (
                    "ConvoKit Wikipedia talk corpus (CC BY-SA 4.0).",
                    f"{r['rows']:,} talk messages.",
                )
                number = f"All {r['batchesVerified']:,} ordered vector files verified. Maximum discrepancy from the 19 saved tag probabilities {r['maxTagAbsError']:.9g}."
            yield emit(
                f"What inputs did {unit} complete for the downstream comparison?",
                "Bind the fixed feature arrays to the registered roster.",
                source,
                unit_size,
                number,
                "coverage",
                f"{r['rows']:,} observations saved and verified.",
                "Feature coverage alone establishes no association with partner liking or site standing.",
            )
        elif unit == "TP126":
            files.append("scripts/w39_leg40_standing.py")
            rows = [
                [
                    k,
                    v["n"],
                    f(v["own"]),
                    f"[{f(v['lo'])}, {f(v['hi'])}]",
                    f"[{f(v['rotatedBand'][0])}, {f(v['rotatedBand'][1])}]",
                    f(v["original"]),
                    v["call"],
                ]
                for k, v in r["tables"].items()
            ]
            yield emit(
                "Does the Respect reading exceed its rotated comparison for site standing?",
                "Compare both registered cells using the same direction and margin rule as TP121.",
                "ConvoKit Wikipedia talk corpus (CC BY-SA 4.0).",
                f"{r['messages']:,} messages and {r['speakers']:,} speakers. {r['eligibleMessages']:,} messages share a conversation with another speaker.",
                table(
                    [
                        "Target",
                        "Speakers",
                        "Partial correlation",
                        "95% interval",
                        "200-rotation band",
                        "TP108 control",
                        "Call",
                    ],
                    rows,
                ),
                "source-specific" if r["control"] else "unchecked",
                (
                    "TP108 control reproduced. "
                    if r["control"]
                    else "Unchecked. The earlier control differed. "
                )
                + " ".join(k + " " + v["call"] + "." for k, v in r["tables"].items()),
                r["limit"],
            )
        elif unit == "TP129-partner":
            files.append("scripts/w39_leg40_partner.py")
            scores = []
            met = []
            for k, v in r["rows"].items():
                label = "acceptance" if k == "Belonging" else k
                scores.append(
                    [
                        label,
                        v["n"],
                        f(v["own"]),
                        f"[{f(v['own_lo'])}, {f(v['own_hi'])}]",
                        f"[{f(v['band_lo'])}, {f(v['band_hi'])}]",
                        v["call"],
                    ]
                )
                if v["call"] == "met":
                    met.append(label)
            yield emit(
                "Whose negotiation language predicts how much the other participant liked them?",
                "Compare the speaker’s mean reading with their partner’s liking after adjusting that rating for the partner’s own points.",
                "CaSiNo, Chawla et al. (2021), CC BY 4.0.",
                f"{r['turns']:,} ordinary turns from {r['participants']:,} dialogue roles in {r['dialogues']:,} negotiations.",
                table(
                    [
                        "Speaker reading",
                        "Roles",
                        "Correlation",
                        "95% dialogue interval",
                        "Rotation band",
                        "Call",
                    ],
                    scores,
                )
                + f"\n\nPoints-adjustment slope {f(r['pointsSlope'])}. Intervals use {r['dialogueDraws']:,} whole-dialogue resamples. The comparison uses {r['rotations']} rotations.",
                "source-specific",
                "Readings meeting the registered comparison were "
                + (", ".join(met) or "none")
                + ".",
                r["limit"],
            )
        elif unit == "TP129-binding":
            files.append("scripts/w39_leg40_negotiation.py")
            c = r["counts"]
            yield emit(
                "Does the held negotiation release include partner liking, satisfaction and own points?",
                "Source binding only.",
                "CaSiNo, Chawla et al. (2021), CC BY 4.0.",
                f"{r['dialogues']:,} dialogues and {r['participantPerspectives']:,} participant perspectives.",
                f"Liking {c['liking']:,}, satisfaction {c['satisfaction']:,}, own points {c['points']:,}. "
                f"Both participants had all three outcomes in {c['completeDialogues']:,} dialogues.",
                "bound",
                "The three outcomes are present for the subsequent Q62 comparison.",
                r["limit"],
            )
        elif unit == "Q24b-close":
            yield emit(
                "How much of the carried blog reader pass finished?",
                "Continue the preserved ordered prefix.",
                "Blog Authorship Corpus.",
                f"{r['rows']:,} further openings.",
                f"The earlier job recorded {r['priorComplete']:,} whole-author rows. The continuation saved {r['valid']:,} valid and {r['rows'] - r['valid']} invalid responses. Every ordinal and saved answer matched the final ordered ledger.",
                "coverage",
                "131,696 of 131,703 continuation answers were valid.",
                "Coverage alone establishes no scientific reader result.",
            )
        elif unit == "Q58":
            files.append("scripts/w39_leg40_gpu.py")
            yield emit("How much of the registered blog timing roster did reader B complete?",
                       "Score the signed-roster openings first and preserve the saved prefix on resumption.",
                       "Blog Authorship Corpus. One reader-marked timing class per opening.",
                       f"{r['valid']:,} valid of {r['rows']:,} openings, including the first {r['prefixRows']:,}.",
                       table(["Timing class", "All openings", "Signed prefix"], [[k,v,r["prefixCounts"].get(k,0)] for k,v in r["responseCounts"].items()]),
                       "coverage", "The original order, both saved prefixes, all timing answers and the released GPU lease were verified.",
                       "These counts describe reader B’s timing judgments. A filler supplies no independent timing labels.")
        elif unit == "Q57":
            yield emit(
                "Which TP120 openings have the full frozen measurements?",
                "Complete both registered author rosters.",
                "Blog Authorship Corpus.",
                f"{r['rows']:,} openings, {r['uniqueTexts']:,} distinct opening texts.",
                f"Roster one contained {r['rosterOne']} authors. Roster two contained {r['rosterTwo']}. The first filler segment has {r['firstValid']:,} eligible openings. We verified {r['batchesVerified']:,} batches. Saved Q20 base vectors, nine channel scores and nineteen tags supplied the inputs to the frozen PRIDE head.",
                "coverage",
                "Ten channel scores and nineteen tags are available for 138,833 openings.",
                "This supplies inputs for the writer-level comparison.",
            )
        elif unit == "Q60":
            yield emit(
                "How many words qualified for the channel word-exclusion test?",
                "Count words in at least twenty distinct texts.",
                SOURCES,
                ", ".join(f"{n:,}" for n in r["documentCounts"])
                + " texts in the three panels.",
                f"The frozen encoder scored {r['rows']:,} distinct words across ten channels. Each channel selected fifty distinct words. {r['batchesVerified']} file hashes matched.",
                "coverage",
                "2,738 words met the document-frequency threshold.",
                "A high score on one word does not establish that it caused a judgment in context.",
            )
        elif unit == "TP114-a":
            files += ["scripts/w39_key_events.py"]
            yield emit(
                "Do the saved channel comparisons favor several needs or one?",
                "The curator predicted several for every channel.",
                SOURCES,
                f"{r['rows']} reference cells and {r['supplementalRows']} later comparison cells.",
                table(
                    ["Channel", "Saved table", "Including agreed story marks"],
                    [
                        [c, v, r["withBlock11Agreed"][c]]
                        for c, v in r["savedTableVerdicts"].items()
                    ],
                )
                + "\n\nAll 65 supplied rows reproduced. The accompanying JSON contains the original estimates, intervals, margins and calls.",
                "mixed",
                "Several needs prevailed for six channels. Four were undecided and none qualified for a single key.",
                r["limit"],
            )
        elif unit.startswith("TP115-"):
            files += ["scripts/w39_leg40_matrix.py"]
            name = unit.split("-")[-1]
            columns = [
                "Reader/channel",
                "Fit / held out",
                "ADD",
                "PROD",
                "FREE",
                "FREE minus PROD [95% interval]",
                "PROD about as well",
            ]
            rows = []
            for k, v in r["tables"].items():
                z = v["result"]
                rows.append(
                    [
                        k,
                        f"{z['n_fit']} / {z['n_new']}",
                        f(z["skill_ADD"]),
                        f(z["skill_PROD"]),
                        f(z["skill_FREE"]),
                        f"{f(z['diff_FREE_PROD'])} [{f(z['diff_FREE_PROD_lo'])}, {f(z['diff_FREE_PROD_hi'])}]",
                        v["verdicts"]["prod_about_as_well"]["word"],
                    ]
                )
            verdicts = Counter(
                v["verdicts"]["prod_about_as_well"]["word"]
                for v in r["tables"].values()
            )
            headline = f"PROD met the margin in {verdicts['met']} of {len(rows)} cells. {verdicts['missed']} missed and {verdicts['undecided']} were undecided."
            yield emit(
                "Does a factored need table transfer as well as a free table?",
                "The factored rule should match the free rule within the prespecified margin.",
                SOURCES,
                f"{len(rows)} channel-by-reader cells on {name}.",
                table(columns, rows),
                "mixed" if r["checked"] else "unchecked",
                headline,
                r["limit"],
            )
        elif unit == "TP116":
            files += ["scripts/w39_leg40_matrix.py"]
            rows = []
            for key, v in r["tables"].items():
                z = v["result"]
                rows.append(
                    [
                        key,
                        z["n_texts"],
                        z["n_writers"],
                        z["n_no_need"],
                        f"{round(z['match_share'] * z['n_scorable'])}/{z['n_scorable']}",
                        f"[{f(z['shuffle_lo'])}, {f(z['shuffle_hi'])}]",
                        f"[{f(z['shuffle_within_lo'])}, {f(z['shuffle_within_hi'])}]",
                        f(z["shuffle_p_within_valence"]),
                        f"{v['careBelowZero']}/{v['careScorable']}",
                    ]
                )
            yield emit(
                "Does the prespecified channel sketch beat both shuffle controls?",
                "Both readers must clear both controls on chat.",
                SOURCES,
                "Nineteen committed signs on chat. Seventeen scorable on events.",
                table(
                    [
                        "Panel/reader",
                        "Texts",
                        "Writers",
                        "No need",
                        "Matching signs",
                        "Shuffle band",
                        "Within-valence band",
                        "Within-valence p",
                        "CARE negative needs",
                    ],
                    rows,
                ),
                "met",
                "Reader B matched 19/19 chat signs and reader W matched 17/19. Both cleared both shuffle controls.",
                r["limit"],
            )
        elif unit == "TP116-blind":
            files.append("scripts/w39_leg40_blind.py")
            rows = []
            for name, v in r["tables"].items():
                rows.append(
                    [
                        name,
                        v.get("n_scorable", 0),
                        f(v.get("match_share")),
                        f(v.get("shuffle_p")),
                        f(v.get("shuffle_p_within_valence")),
                    ]
                )
            yield emit(
                "How well does reader W’s single blind guess match the saved signs?",
                "This comparator has no decision threshold for the registered sketch.",
                SOURCES,
                "One response, scored on chat and recalled events.",
                table(
                    [
                        "Panel and marks",
                        "Scorable signs",
                        "Match share",
                        "Shuffle p",
                        "Within-valence p",
                    ],
                    rows,
                ),
                "descriptive",
                f"The parser recorded {len(r['interpretation']['issues'])} missing or ambiguous entries.",
                r["limit"],
            )
        elif unit.startswith("TP114-b-"):
            files += ["scripts/w39_leg40_mask.py"]
            rows = []
            for key, v in r["tables"].items():
                z = v.get("result", {})
                rows.append(
                    [
                        key,
                        v["texts"],
                        v["writers"],
                        f(z.get("diff_SEV_ONE")),
                        f"[{f(z.get('diff_SEV_ONE_lo'))}, {f(z.get('diff_SEV_ONE_hi'))}]",
                        v["call"],
                    ]
                )
            calls = Counter(v["call"] for v in r["tables"].values())
            yield emit(
                "Do several needs still help after excluding each channel’s highest-scoring words?",
                "The curator predicted a gain for every channel.",
                SOURCES,
                f"{len(rows)} reserved transfer cells on {r['source']}.",
                table(
                    [
                        "Reader/channel",
                        "Eligible texts",
                        "Writers",
                        "Several minus one",
                        "95% interval",
                        "Call",
                    ],
                    rows,
                ),
                "filtered transfer",
                f"{calls['several']} several, {calls['one as well']} one as well, {calls['could not say']} undecided.",
                r["limit"],
            )
        elif unit.startswith(("TP117-", "TP118-", "TP119-")):
            files += ["scripts/w39_leg40_topics.py"]
            yield emit(
                r["question"],
                r["prediction"],
                r["source"],
                r["size"],
                r["numbers"].replace("topics, both met ", "topics, the topic mix met "),
                r["verdict"],
                r["headline"].replace(
                    "topics, both met ", "topics, the topic mix met "
                ),
                r["limit"],
            )
        elif unit == "TP120-reader-roster":
            files.append("scripts/w39_leg40_reader_roster.py")
            yield emit("How many roster openings have both workstation readings?",
                       "Check the saved scores against the original signed roster and protocols.",
                       "Blog Authorship Corpus.", f"{r['rows']:,} ordered openings.",
                       f"G24 covered {r['earlier']:,} earlier openings and G33 supplied {r['newNeed']:,}. "
                       f"{r['needValid']:,} need and direction judgments and {r['timingValid']:,} timing judgments were valid.",
                       "coverage", "Every signed opening has both workstation readings.", r["limit"])
        elif unit in ("TP131-recall-timing","TP132-recall-timing"):
            files.append("scripts/w39_leg40_recall_controls.py")
            size = f"{r['sourceRows']:,} recalled events from {r['writers']:,} writers."
            if unit.startswith("TP131"):
                rows = []
                for k,v in sorted(r["rows"].items()):
                    c = v["result"]
                    rows.append([k,c["n_a"],c["n_b"],f(c["strat"]),f(c["strat_lo"]),f(c["strat_hi"]),f(c["band_lo"]),f(c["band_hi"]),v["original"],v["variant"]])
                changes = sum(row[-1]!=row[-2] for row in rows)
                yield emit("Do event timing contrasts change with the reader or when tag directions are kept?",
                           "Vary the timing reader or retain tag directions under the agreed timing rule.",
                           "Crowd-enVENT (CC BY 4.0).", size,
                           table(["Variant/channel","Ahead","Landed","Contrast","95% low","95% high","Rotation low","Rotation high","Original","Variant"],rows),
                           "descriptive",f"{changes} of {len(rows)} verdicts changed.",r["limit"])
            else:
                rows = [[k,*[v["counts"].get(t,0) for t in ("met","missed","undecided","void")], *v["movedRange"]] for k,v in r["rows"].items()]
                yield emit("How often does the recalled-event timing contrast survive a shuffled criterion?",
                           "Repeat the original higher-than-zero and rotation test on 200 within-source shuffles.",
                           "Crowd-enVENT (CC BY 4.0).",size,
                           table(["Channel","Met","Missed","Undecided","Void","Least rows moved","Most rows moved"],rows),
                           "shuffle control",f"{sum(v[1] for v in rows)} of {200*len(rows)} shuffled comparisons met the original rule.",r["limit"])
        elif unit in ("TP120-first", "TP120-rotated") or unit.startswith("TP120-timing-"):
            files.append("scripts/w39_leg40_slopes.py")
            timing = unit.startswith("TP120-timing-")
            rotated = unit.endswith("rotated")
            rows = []
            for name, v in sorted(r["tables"].items()):
                if not rotated:
                    x = v["result"]["heldout"]["own_slopes_minus_stranger_slopes"]
                    rows.append(
                        [
                            name,
                            f(x["d"]),
                            f"[{f(x['d_lo'])}, {f(x['d_hi'])}]",
                            v.get("ownSlopes", "descriptive"),
                        ]
                    )
                else:
                    bounds = v["band"]
                    rows.append(
                        [
                            name,
                            v["finite"],
                            f"[{f(bounds[0])}, {f(bounds[1])}]" if bounds else "void",
                        ]
                    )
            columns = (
                ["Roster/channel/fit", "Own minus other", "95% interval", "Call"]
                if not rotated
                else ["Roster/channel/fit", "Finite rotations", "Rotated band"]
            )
            c, agree = r["counts"], r["g24"]
            comparison = ""
            if rotated:
                parent_name = unit.removesuffix("-rotated") if timing else "TP120-first"
                observed_file = next(p for p in store.files(ROOT) if p.endswith("/results/" + parent_name + ".json"))
                observed = json.loads(store.read(observed_file))["aggregate"]
                if observed["counts"] != c or observed["g24"] != agree or observed.get("timingPrefix") != r.get("timingPrefix") or observed.get("readerAgreement") != r.get("readerAgreement"):
                    raise ValueError("The observed and rotated writer rosters differ")
                files.append(observed_file)
                joined = []
                for name, value in sorted(r["tables"].items()):
                    if not name.endswith("/topics"):
                        continue
                    plain = observed["tables"][name.replace("/topics", "/plain")]
                    adjusted = observed["tables"][name]
                    effect = "own_slopes_minus_stranger_slopes"
                    before = plain["result"]["heldout"][effect]["d"]
                    after = adjusted["result"]["heldout"][effect]["d"]
                    band = value["band"]
                    if value["finite"] != 200 or not band:
                        raise ValueError(
                            "Writer comparison requires all registered rotations"
                        )
                    own = (
                        plain["ownSlopes"] == adjusted["ownSlopes"] == "met"
                        and before > 0
                        and after >= before / 2
                        and after > band[1]
                    )
                    rival = plain["ownSlopes"] == "met" and (
                        adjusted["ownSlopes"] != "met" or after < before / 2
                    )
                    joined.append(
                        [
                            name.split("/")[1],
                            f(before),
                            f(after),
                            f(after / before) if before else "—",
                            "yes" if own else "no",
                            "yes" if rival else "no",
                            "yes" if band[0] <= after <= band[1] else "no",
                        ]
                    )
                comparison = "\n\n" + table(
                    [
                        "Channel",
                        "Plain gain",
                        "Topic-adjusted gain",
                        "Fraction retained",
                        "Own-weight rule",
                        "Topic-mix rule",
                        "Inside rotated band",
                    ],
                    joined,
                )
            yield emit(
                "Do a writer’s weights on need and timing transfer between her openings?" if timing else "Do a writer’s own need weights transfer between her openings?",
                "The signed roster must clear both fits, retain at least half the gain, and beat the rotated band.",
                "Blog Authorship Corpus.",
                (f"{c['signedRoster']} signed-roster writers. {r['timingPrefix']['valid']:,} valid B timing answers in the first {r['timingPrefix']['rows']:,} openings."
                 if timing else f"{c['signedRoster']} writers in the signed roster and {c['validRoster']} in the descriptive roster."),
                f"Readers agreed on both need and change for {agree['sameBoth']:,} of {agree['valid']:,} valid pairs "
                f"in the first {agree['prefix']:,} openings.\n\n"
                + (f"The {r['readerAgreement']['filter']} restriction retains {r['readerAgreement']['kept']:,} openings "
                   f"and {r['readerAgreement']['writers']} writers. The number of writers with at least 100 signed observations "
                   f"falls to {r['readerAgreement']['writersStillAt100Signed']}. Recovery at the smaller counts is unestablished.\n\n" if "readerAgreement" in r else "")
                + table(columns, rows)
                + comparison
                + ("\n\nAn exactly reversed repeat correlation (r = −1) has an undefined Spearman–Brown correction. "
                   "The supplied operator stopped before returning held-out skill on these draws. The counts below show "
                   "where the registered held-out point was calculated separately with the same fitted weights, writer pairing "
                   "and test halves. The calculation was checked against saved plain and topic-adjusted controls.\n\n"
                   + table(["Roster/channel/fit", "Points recovered"], [[k, v["undefinedRepeatRecoveries"]] for k, v in sorted(r["tables"].items()) if v.get("undefinedRepeatRecoveries")])
                   if any(v.get("undefinedRepeatRecoveries") for v in r["tables"].values()) else ""),
                "component" if r["control"] else "unchecked",
                (
                    "The author-count control reproduced."
                    if r["control"]
                    else "Unchecked. The author-count control differed."
                )
                + " The interpretation uses the plain fit, the topic-adjusted fit and the rotated band together.",
                r["limit"]
                + " At 100 openings the simulated middling-spread weight recovery was .40 to .45, "
                "with a null upper bound of .06 to .07. At 200 it was .51 to .58, against .10 to .11. "
                "At the smaller size, 16% to 21% of fitted-weight variance reflected the writer.",
            )
        elif unit == "TP121":
            files.append("scripts/w39_leg40_competence.py")
            control = r["control"]
            good = control["original"]["matched"] and control["directionReproduces"]
            rows = []
            for name, v in r["tables"].items():
                c = v["cell"]
                rows.append(
                    [
                        name,
                        v["counts"],
                        f(c["own"]),
                        f"[{f(c['own_lo'])}, {f(c['own_hi'])}]",
                        f"[{f(c['band_lo'])}, {f(c['band_hi'])}]",
                        v["verdict"],
                    ]
                )
            headline = (
                f"The held-out competence comparison was {r['tables']['support/competence']['verdict']}. "
                f"The event self-control transfer was {r['tables']['events/self_control']['verdict']}."
            )
            if not good:
                headline = (
                    "Unchecked. The positive control or saved-direction check differed. "
                    + headline
                )
            vals = ", ".join(f(v) for v in control["original"]["observed"])
            yield emit(
                "Does a fixed competence head carry to other writers and to recalled events?",
                "The head should clear the held-out competence comparison.",
                "Foundational Tests of the Need-Support Model and Crowd-enVENT recalled events.",
                f"{r['counts']['train']} training writers, {r['counts']['test']} held-out writers, "
                f"{r['counts']['events']} recalled events.",
                f"The positive control returned estimate and interval {vals}. The saved direction gave "
                f"{f(control['reapplied'])} against {f(control['expectedTransfer'])}.\n\n"
                + table(
                    [
                        "Source and rating",
                        "Rows",
                        "Correlation",
                        "95% interval",
                        "Rotated band",
                        "Call",
                    ],
                    rows,
                ),
                "source-specific" if good else "unchecked",
                headline,
                r["limit"],
            )
        elif unit.startswith("TP122-"):
            files.append("scripts/w39_leg40_play.py")
            c = r["heldOut"]
            yield emit(
                "Which rating does PLAY follow in a disjoint set of writers?",
                "Select the largest absolute discovery correlation and test once on the other writers.",
                r["source"],
                f"{r['writers']} writers, including {r['heldOutWriters']} reserved for confirmation.",
                f"Discovery selected {r['selected']} with sign {r['discoverySign']}. "
                f"The earlier atlas selected {r['earlierAtlasTop']}. Held-out correlation {f(c['own'])}, "
                f"95% interval [{f(c['own_lo'])}, {f(c['own_hi'])}], "
                f"rotated band [{f(c['band_lo'])}, {f(c['band_hi'])}].",
                r["verdict"],
                f"The held-out {r['selected']} comparison was {r['verdict']}.",
                r["limit"],
            )
        elif unit == "TP125-forum":
            files.append("scripts/w39_leg40_forum.py")
            c, v = r["counts"], r["lift"]
            headline = f"Sadness lift with caring was {f(v['lift_ab'])}. Compared with admiration it was {f(v['ratio'])}."
            if not r["control"]:
                headline = "Unchecked. The released-comment count differs. " + headline
            yield emit(
                "Is sadness paired with caring more than with admiration?",
                "Both the caring lift and its ratio to the admiration lift must exceed one.",
                "GoEmotions, Demszky et al. (2020), Apache 2.0.",
                f"{c['released']:,} labelled comments and {c['clusters']:,} resampling groups.",
                f"Caring {c['caring']:,}, sadness {c['sadness']:,}, admiration {c['admiration']:,}, "
                f"gratitude {c['gratitude']:,}. Caring with sadness {v['n_ab']:,}, admiration with sadness {v['n_cb']:,}. "
                f"The caring lift was {f(v['lift_ab'])} [{f(v['lift_ab_lo'])}, {f(v['lift_ab_hi'])}]. "
                f"Its ratio to admiration was {f(v['ratio'])} [{f(v['ratio_lo'])}, {f(v['ratio_hi'])}]. "
                f"Each of {c['unknownAuthorComments']:,} comments without an identifiable writer formed its own group.",
                r["verdict"] if r["control"] else "unchecked",
                headline,
                r["limit"],
            )
        elif unit == "TP124-gate":
            files.append("scripts/w39_leg40_agreement.py")
            import math

            (a, b), (c, d) = r["matrixBRowsWColumns"]
            n = a + b + c + d
            disagreement = (a + b) * (b + d) + (c + d) * (a + c)
            check = 1 - n * (b + c) / disagreement if disagreement else None
            if (
                n != r["usable"]
                or ((check is None) != (r["kappa"] is None))
                or (
                    check is not None
                    and not math.isclose(check, r["kappa"], abs_tol=1e-12)
                )
            ):
                raise ValueError("Independent agreement calculation differs")
            word = "met" if r["passed"] else "missed"
            yield emit(
                "Do the two readers agree that someone close is hurting?",
                "Cohen’s kappa must reach .60 before the larger study starts.",
                "Original EmpatheticDialogues and Crowd-enVENT pilot.",
                f"{r['rows']} registered texts and {n} usable pairs.",
                table(
                    ["B / W", "Close or none", "Hurting"],
                    [["Close or none", a, b], ["Hurting", c, d]],
                )
                + f"\n\nMissing B {r['missing']['B']}, W {r['missing']['W']}, both {r['missing']['both']}.",
                word,
                f"The agreement gate was {word}, with kappa {f(r['kappa'])} against .60.",
                "These judgments establish agreement on this pilot. The need comparison requires its own measurements.",
            )
        else:
            raise ValueError(f"No Round 40 report for {unit}")
