"""Reports from the seven Spark CPU tables and the verified preparation and transfer receipts."""

from week_second_block_reports import PRIVATE, WAVES, reviewed

FOLDER = "docs/exchange/r39/block-05/"
SOURCE = FOLDER + "closure.json"
PIN = "7005b49c0595ac02caf44ab24030fc665ea425fed19b3797c74cf21e5cb077ef"
COSO = "CoSoWELL Release 2, an older-adult writing cohort."
DETAILS = {
    "TP97a": (
        "How do contact, network size and loneliness relate to social content in personal stories?",
        "The curator expected contact and network to be at least as large as loneliness. The rival expected loneliness to be larger.",
        COSO,
        "1,264 matched people across 1,437 sessions. The contact, network and loneliness rows use 1,261, 1,259 and 1,260 people.",
        "descriptive",
        "The frozen group's signed contact and network correlations exceeded its loneliness correlation by .210 and .227. Both reader marks also had positive signed differences. These differences do not compare absolute magnitudes.",
    ),
    "TP97b": (
        "Do the channels distinguish stories assigned to the future and past?",
        "SEEKING should be higher for the future and SADNESS and PRIDE higher for the past.",
        COSO,
        "2,944 narratives per time prompt. Session-stratified intervals resampled writers.",
        "met",
        "All three directional predictions cleared their intervals.",
    ),
    "TP97c": (
        "Do readings repeat across prompts and retain survey ties after picture adjustment?",
        "Tag groups were expected to repeat more across personal stories. Channel comparisons were descriptive.",
        COSO,
        "11,775 narratives from 1,506 writers, with 1,264 linked to the survey.",
        "descriptive",
        "The Belonging group correlated .113 across past and future prompts and .039 between past and picture description. SEEKING also showed a larger personal-story estimate.",
    ),
    "TP97d": (
        "Did FEAR change between the pre-pandemic and spring 2020 sessions?",
        "FEAR should be higher in yesterday and future stories, with distant-past FEAR no higher at the .10 margin.",
        COSO,
        "11,775 narratives from 1,506 writers across all prompts. The table gives effective counts for each contrast.",
        "met",
        "FEAR increased by .0174 [.0067, .0279] in yesterday and future stories. Distant-past FEAR met the registered no-higher rule.",
    ),
    "TP94f": (
        "How well did three direct readers and frozen channels recover the writers’ emotion ratings?",
        "Compare each reader on the same reports, retaining missing arms and ambiguity in the choice of emotion.",
        WAVES,
        "3,456 long and 3,237 short reports from 1,152 writers. Reader C scored long reports only.",
        "descriptive",
        "On long reports, reader C’s anxiety correlation was .629 versus .613 for B and .611 for W. C minus B on common reports was .0166 [.0066, .0265].",
    ),
    "TP94g": (
        "Do need marks identify the concerns reported by writers?",
        "Each matching concern should exceed its cross comparisons.",
        WAVES,
        "1,152 writers for each of three concerns.",
        "mixed",
        "The body and money rows met their comparisons. The belonging row was undecided.",
    ),
    "TP107d": (
        "Do Worry Waves regressions transfer to ratings in two other sources?",
        "Anxiety and sadness were expected to transfer. Anger was expected to miss.",
        WAVES
        + " Crowd-enVENT and the Foundational Need-Support studies provided the targets.",
        "6,693 training texts from 1,152 writers. The new sources supplied 6,600 reports from 2,379 writers and 396 mood-rated episodes.",
        "mixed",
        "Happiness transferred to the mood items at .265 [.174, .359]. Sadness and anger were undecided. Anxiety and relaxation missed on the event writers’ trait self-descriptions.",
    ),
}


def num(value):
    return "unavailable" if value is None else f"{value:.5f}"


def point(label, value, lo, hi, suffix=""):
    return f"- {label} · {num(value)} [{num(lo)}, {num(hi)}]{suffix}."


def figures(card, result):
    tables = result["tables"]
    if card == "TP94f":
        for length, group in tables.items():
            for emotion, arms in group["correlations"].items():
                for role, row in arms.items():
                    interval = row.get("interval") or [None, None]
                    yield point(
                        f"{length}, {emotion}, {role}",
                        row.get("estimate"),
                        *interval,
                        f", n = {row.get('rows', 0)}",
                    )
            for role, row in group["chosenEmotion"].items():
                yield f"- {length}, {role} · {row['uniqueHits']}/{row['used']} unique hits, {row['possibleHits']} possible hits including ties."
    elif card == "TP94g":
        for row in tables["result"]["pairs"]:
            key = result["outcomeOrder"][row["q"]]
            yield point(
                key,
                row["own"],
                row["own_lo"],
                row["own_hi"],
                ", " + tables["verdicts"][key]["verdict"],
            )
    elif card == "TP107d":
        for panel, group in tables.items():
            for name, row in zip(
                group["ratings"], group["result"]["columns"], strict=True
            ):
                yield point(
                    panel + ", " + name,
                    row["r_transfer"],
                    row["r_transfer_lo"],
                    row["r_transfer_hi"],
                    ", " + group["verdicts"][name]["verdict"],
                )
    else:
        for key, row in tables.items():
            if "difference" in row:
                yield point(key, row["difference"], *row["interval"])
            else:
                v = row.get("result", row)
                if "pairs" in v:
                    p = v["pairs"][0]
                    yield point(
                        key, p["own"], p["own_lo"], p["own_hi"], f", n = {p['n']}"
                    )
                else:
                    yield point(
                        key,
                        v["strat"],
                        v["strat_lo"],
                        v["strat_hi"],
                        ", " + row["verdict"]["word"] if "verdict" in row else "",
                    )


def reports(store, report):
    if SOURCE not in store.files(FOLDER):
        return
    c = reviewed(store, SOURCE, PIN)
    for card, info in c["cards"].items():
        path = FOLDER + "results/" + card + ".json"
        packed = reviewed(store, path, info["aggregatePin"])
        if packed["sourceReceiptPin"] != info["files"]["result.json"]:
            raise ValueError("Block 5 source identity differs")
        r = packed["result"]
        q, g, s, n, v, h = DETAILS[card]
        yield report(
            "R39-" + card,
            "2026-11-30",
            q,
            g,
            s,
            n,
            "\n".join(figures(card, r)),
            v,
            h,
            r["limit"],
            PRIVATE,
            [path, SOURCE],
        )
    for metadata in c["lanes"].values():
        for key, unit in metadata["units"].items():
            if unit["state"] != "done" or key.startswith("card-"):
                continue
            if key == "Q37-coso-vectors":
                n = "11,775 narratives across 118 batches."
                s = COSO
                h = "Recovered the missing need-encoder vectors and verified all 19 tag outputs against the original run."
            elif key == "prepare-event-targets" or key == "upload-event-targets":
                n = "6,600 reports, two numeric targets."
                s = "Crowd-enVENT, CC BY 4.0."
                h = "Bound the anxiety and calm self-descriptions to the original report order."
            else:
                suffix = key.removeprefix("upload-G19-")
                count = {
                    "envent": 6600,
                    "Q30-change": 25910,
                    "foundational-need-support": 1104,
                    "real-world-worry-waves": 3456,
                }[suffix]
                n = f"{count:,} saved report predictions."
                s = "The completed workstation G19 " + suffix + " panel."
                h = "Verified the copied predictions and completion receipt against their workstation hashes."
            yield report(
                "R39-" + key,
                "2026-11-30",
                "Did the registered preparation or transfer complete?",
                "Preserve the original rows and source identity.",
                s,
                n,
                f"{unit['seconds']:.2f} seconds. Worker exit 0.",
                "descriptive",
                h,
                "This unit establishes input coverage. Its downstream study has a separate result.",
                PRIVATE,
                [FOLDER + "startup.json", SOURCE],
            )
