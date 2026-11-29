"""R48 representations of the released chat prefix tables."""

import json


def reports(store, Report, table, aggregate, valid):
    files = store.files(valid)
    for name in (
        "TP67-agency-chat",
        "TP74-chat",
        "TP77-standing-chat",
        "TP77-standing-extension",
        "TP88-BW",
    ):
        stem = "readers-" + name.lower()
        if aggregate(stem) not in files:
            continue
        result = store.tables(stem)
        records = [
            json.loads(line)
            for line in store.read(valid + "EVIDENCE_LEDGER.jsonl").splitlines()
        ]
        [row] = [r for r in records if r["id"] == result["ledger"]]
        if (
            row["data"] != aggregate(stem)
            or row["estimate"]["sourceReceiptPin"] != result["sourceReceiptPin"]
        ):
            raise ValueError("Standing result and evidence row differ")
        data = result["tables"]
        source = "EmpatheticDialogues, CC BY-NC 4.0."
        if name == "TP88-BW":
            source += " Crowd-enVENT, CC BY 4.0."
            size = "24,850 chat situations and 6,600 recalled events."
            quantities = table(
                [
                    "Source",
                    "Field",
                    "B valid",
                    "W valid",
                    "Joint",
                    "Kappa",
                    "95% interval",
                    "DX use",
                ],
                [
                    [
                        panel,
                        field,
                        d["BValid"],
                        d["WValid"],
                        d["paired"],
                        d[field]["kappa"]["value"],
                        d[field]["kappa"]["interval"],
                        d[field]["tier"],
                    ]
                    for panel, d in data.items()
                    for field in ("need", "change")
                ],
            )
        elif name == "TP77-standing-extension":
            source += " Crowd-enVENT, CC BY 4.0. GoEmotions, Apache 2.0."
            size = f"43,021 reports including 6,600 recalled events and 11,571 forum comments. {result['source']['unknownForumWritersAsSingleComments']} unidentified forum writers used comment-specific clusters."
            quantities = table(
                [
                    "Source",
                    "Field",
                    "Paired",
                    "B only",
                    "W only",
                    "Both missing",
                    "Kappa",
                    "95% interval",
                    "CW use",
                ],
                [
                    [
                        panel,
                        field,
                        v["jointlyValid"],
                        v["BOnly"],
                        v["WOnly"],
                        v["bothMissing"],
                        v["value"],
                        v["interval"],
                        v["CW"],
                    ]
                    for panel, d in data.items()
                    for field, v in d.items()
                ],
            )
        elif name == "TP77-standing-chat":
            quantities = table(
                [
                    "Field",
                    "B only",
                    "W only",
                    "Both missing",
                    "Paired",
                    "Kappa",
                    "95% interval",
                    "Use",
                ],
                [
                    [
                        field,
                        v["BOnly"],
                        v["WOnly"],
                        v["bothMissing"],
                        v["jointlyValid"],
                        v["value"],
                        v["interval"],
                        v["CW"],
                    ]
                    for field, v in data.items()
                ],
            )
            for field, v in data.items():
                quantities += (
                    "\n\n"
                    + field
                    + " · B in rows and W in columns.\n\n"
                    + table(
                        ["B / W", *v["levels"]],
                        [
                            [level, *counts]
                            for level, counts in zip(
                                v["levels"], v["contingency"], strict=True
                            )
                        ],
                    )
                )
            size = "24,850 chat situations from 810 writers. The conditional earned table uses only joint rises."
        elif name == "TP67-agency-chat":
            quantities = table(
                ["Word", "Own", "Close", "Other", "No one", "Invalid"],
                [
                    [
                        word,
                        *[
                            v["counts"][k]
                            for k in ("own", "close", "other", "no_one", "invalid")
                        ],
                    ]
                    for word, v in data.items()
                ],
            )
            entries = []
            for word, v in data.items():
                for pair, cell in v["pairs"].items():
                    raw = cell.get("difference", {})
                    sd = cell.get("differenceInSD", {})
                    entries.append(
                        [
                            word,
                            pair,
                            cell.get("writers"),
                            raw.get("value"),
                            raw.get("interval"),
                            sd.get("value"),
                            sd.get("interval"),
                            cell.get("reason", "—"),
                        ]
                    )
            quantities += "\n\n" + table(
                [
                    "Word",
                    "Contrast",
                    "Writers",
                    "Difference",
                    "95% interval",
                    "Within-word SD",
                    "95% interval",
                    "Unavailable reason",
                ],
                entries,
            )
            size = "3,272 situations across four assigned words. The original chat roster contains 24,850 situations."
        else:
            entries = []
            for word, contrasts in data.items():
                for label, arm in contrasts.items():
                    for col, cell in arm["outcomes"].items():
                        d = cell.get("difference", {})
                        entries.append(
                            [
                                word,
                                label,
                                col,
                                arm["CW"],
                                cell["left"],
                                cell["right"],
                                cell["writers"],
                                d.get("value"),
                                d.get("interval"),
                            ]
                        )
            quantities = table(
                [
                    "Word or source",
                    "Contrast",
                    "Outcome",
                    "Mark use",
                    "Left",
                    "Right",
                    "Writers",
                    "Difference",
                    "95% interval",
                ],
                entries,
            )
            size = "24,850 chat situations from 810 writers. Each row gives its own eligible groups."
        yield Report(
            name,
            row["date"],
            row["question"],
            row["bar"],
            source,
            size,
            quantities,
            "measured",
            row["verdict"],
            row["limit"],
            "The linked aggregate contains the numerical tables. Individual marks and identifiers stay private.",
            [aggregate(stem), "scripts/day_land_standing_prefix.py"],
        )
