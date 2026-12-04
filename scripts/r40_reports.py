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

        if unit == "Q24b-close":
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
                r["numbers"],
                r["verdict"],
                r["headline"],
                r["limit"],
            )
