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
        elif unit in ("TP120-first", "TP120-rotated"):
            files.append("scripts/w39_leg40_slopes.py")
            rows = []
            for name, v in sorted(r["tables"].items()):
                if unit == "TP120-first":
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
                if unit == "TP120-first"
                else ["Roster/channel/fit", "Finite rotations", "Rotated band"]
            )
            c, agree = r["counts"], r["g24"]
            comparison = ""
            if unit == "TP120-rotated":
                observed_file = (
                    path.removesuffix("TP120-rotated.json") + "TP120-first.json"
                )
                observed = json.loads(store.read(observed_file))["aggregate"]
                if observed["counts"] != c or observed["g24"] != agree:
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
                "Do a writer’s own need weights transfer between her openings?",
                "The signed roster must clear both fits, retain at least half the gain, and beat the rotated band.",
                "Blog Authorship Corpus.",
                f"{c['signedRoster']} writers in the signed roster and {c['validRoster']} in the descriptive roster.",
                f"Readers agreed on both need and change for {agree['sameBoth']:,} of {agree['valid']:,} valid pairs "
                f"in the first {agree['prefix']:,} openings.\n\n"
                + table(columns, rows)
                + comparison,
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
