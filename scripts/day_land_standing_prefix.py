"""File only released DU chat comparisons after both calculations agree."""

import argparse
from datetime import datetime
from zoneinfo import ZoneInfo

from day_land_ceilings import verified
from rapid_land import PUBLIC, put
from tompathy_engine.eval.evidence import append


def record(card, source, tables):
    if card == "TP77-forum-sentences":
        if (source["forumSentences"] != 17755 or set(tables) != {"change", "when", "whose"}
                or any(v["roster"] != 17755 or v["clusters"] != source["writers"] for v in tables.values())):
            raise ValueError("Different full forum census or fields")
        return (card, "Do readers B and W agree on change, timing and agency over the full held-out forum?",
                {k: v["value"] for k, v in tables.items()},
                "CW permits use at kappa 0.60 and description from 0.40 to below 0.60.",
                "Full forum panel: " + ", ".join(f"{k} {v['CW']}" for k, v in tables.items()) + ".",
                "Reader agreement measures consistency on these comments. B and W can share mistakes. The ISEAR source has no paired W arm.")
    if card == "TP77-event-ratings":
        fields = tables["fields"]
        if (
            len(fields) != 8
            or list(source["fields"]) != list(dict.fromkeys(source["fields"]))
            or set(fields) != set(source["fields"])
            or any(v["paired"] != 6600 for v in fields.values())
        ):
            raise ValueError("Different event reader census or fields")
        return (
            card,
            "How well do the readers agree on event appraisals, and how well does W read the writer’s own responsibility?",
            {
                "readerKappas": {k: v["kappa"]["value"] for k, v in fields.items()},
                "writerResponsibilityRank": tables["W-writer"]["rank"],
            },
            "Unweighted B/W kappa of at least 0.60 permits use, and 0.40 to below 0.60 permits description.",
            "Source-specific reader agreement measured on the complete event roster.",
            "Reader agreement can reflect shared errors. The human comparison covers only responsibility and uses one self-rating per event.",
        )
    if card == "TP84-marks":
        if source["draws"] != 2000 or source["DX"] != tables["useTier"]:
            raise ValueError("Unexpected TP84 reader use or draws")
        chat = tables["panels"].get("ed/assignedLoss/pooled", {})
        return (
            card,
            "Which need has the strongest SADNESS reading on losses?",
            {
                "useTier": source["DX"],
                "assignedChatReports": chat.get("reports"),
                "belonging": chat.get("outcomes", {})
                .get("perpendicular", {})
                .get("groups", {})
                .get("belonging"),
            },
            "Primary chat Belonging difference must clear zero under CX and be uniquely largest.",
            chat.get("verdict", "Use the registered tag table."),
            "Closeness to the training pattern can raise a SADNESS score. Each event has one independent writer intensity rating.",
        )
    if card == "TP82-marks":
        if (
            source["cellFamily"] != 70
            or source["writerDraws"] != 2000
            or tables["DX"] != source["DX"]
        ):
            raise ValueError("Different TP82 need comparison or use tier")
        return (
            card,
            "Which channel readings rise with reader B’s named need within an assigned word?",
            {
                "needTier": tables["DX"],
                "lossTier": tables["lossTier"],
                "highestByPanel": {
                    k: v["highest"] for k, v in tables["panels"].items()
                },
            },
            "Positive cells must clear zero, the CX near-bar rule and the 0.10 false discovery adjustment over 70 places.",
            "Reader need use: "
            + tables["DX"]
            + ". Loss-subset use: "
            + tables["lossTier"]
            + ".",
            "Both the channel and the need mark read the same report. The null simulations occasionally called a lone key.",
        )
    if card == "TP88-discrimination":
        tier = source["DX"]
        if tier != tables["DX"] or set(tables["panels"]) != (
            {"ed", "envent"} if tier in ("usable", "descriptive") else set()
        ):
            raise ValueError("Measured discrimination disagrees with the B/W gate")
        evidence = {
            src: {
                g: by_need[g].get("ownLeadsAbove")
                for g in ("belonging", "respect", "body")
            }
            for src, by_need in tables["panels"].items()
        }
        return (
            card,
            "Can mapped tags distinguish reader B’s need within the assigned feeling word?",
            {"DX": tier, "predictionsBySource": evidence},
            "At least 200 named reports per source. The own group must lead all other map groups and exceed its rotated upper band.",
            f"B/W use: {tier}. "
            + (
                "See the source-specific verdicts."
                if evidence
                else "Comparison withheld."
            ),
            "The yardstick is one reader’s judgment of a short text. Writer need ratings were unavailable.",
        )
    if card == "TP88-bw":
        if (
            tables["combined"]["reports"],
            tables["ed"]["reports"],
            tables["envent"]["reports"],
        ) != (31450, 24850, 6600):
            raise ValueError("Different B/W need roster")
        values = {k: tables["combined"][k]["kappa"] for k in ("need", "change")}
        return (
            "TP88-BW",
            "Do B and W agree on need and change across the complete roster?",
            values,
            "Use each field’s full B/W kappa under the original DX thresholds.",
            f"Need {tables['combined']['need']['tier']}. Change {tables['combined']['change']['tier']}.",
            "Two readers judge the same text. Their consistency cannot establish the writer’s need.",
        )
    if card == "TP77-standing-extension":
        if (
            source["counts"] != {"ed": 24850, "envent": 6600, "go": 11571}
            or tables["all"]["whose"]["roster"] != 43021
        ):
            raise ValueError("Different full standing roster")
        values = {
            f: {"kappa": r["value"], "interval": r["interval"], "CW": r["CW"]}
            for f, r in tables["all"].items()
        }
        return (
            "TP77-standing-extension",
            "Does standing agreement hold across events, forum comments and the whole roster?",
            values,
            "Nominal kappa at least 0.60 is usable. A value from 0.40 to below 0.60 permits description.",
            "Full-roster and source-specific standing agreement measured.",
            "The pooled estimate combines different sources. Some unidentified forum authors have one comment per cluster.",
        )
    if card == "DU-standing-inputs":
        if source["counts"] != {"ed": 24850} or tables["whose"]["clusters"] != 810:
            raise ValueError("Different standing agreement panel")
        values = {
            k: {
                "kappa": v["value"],
                "interval": v["interval"],
                "CW": v["CW"],
                "joint": v["jointlyValid"],
            }
            for k, v in tables.items()
        }
        return (
            "TP77-standing-chat",
            "How closely do B and W agree on the original chat standing panel?",
            values,
            "Each field uses nominal kappa. Usable at 0.60, weak from 0.40, otherwise not used.",
            "Chat agreement measured on the complete original chat prefix.",
            "Readers can agree on an incorrect interpretation. Earning a rise also has a conditional two-category table.",
        )
    if card == "TP67-agency-prefix":
        if (
            source["roster"] != 24850
            or sum(v["reports"] for v in tables.values()) != 3272
        ):
            raise ValueError("Different TP67 four-word panel")
        values = {
            w: {
                k: v.get("differenceInSD", {}).get("value")
                for k, v in row["pairs"].items()
            }
            for w, row in tables.items()
        }
        cw = source["agencyCW"]
        text = (
            {
                "not used": "Agency is below the agreement floor. Counts only.",
                "weak": "Agency agreement is weak. All eligible contrasts are descriptive.",
                "usable": "Agency agreement is usable. The four word-specific contrasts are filed.",
            }
        )[cw]
        return (
            "TP67-agency-chat",
            "Does PRIDE differ for the writer's own, a close person's or another person's doing?",
            {"agencyKappa": source["agencyKappa"], "standardizedDifferences": values},
            "At least 50 reports on both sides within each word. CW governs interpretation.",
            text,
            "The division rests on a reader’s attribution. The word proud can describe someone else.",
        )
    if card != "TP74-chat-prefix" or (source["reports"], source["writers"]) != (
        24850,
        810,
    ):
        raise ValueError("Different TP74 source or panel")
    rows = tables["all"]
    values = {
        k: {
            col: v.get("difference", {}).get("value")
            for col, v in item["outcomes"].items()
        }
        for k, item in rows.items()
    }
    gate = rows["earned-minus-unearned"]["CW"]
    if gate == "usable":
        effects = [
            rows[label]["outcomes"][col].get("difference", {})
            for label in ("earned-minus-unearned", "unearned-minus-no-rise")
            for col in ("PRIDE", "Respect")
        ]
        if all(
            v.get("interval") and v["interval"][0] > 0 and v.get("nearBar") is False
            for v in effects
        ):
            text = "All four pooled directional intervals are above zero and clear the boundary check. The family verdict awaits the multiplicity check."
        elif any(
            v.get("interval") and v["interval"][1] < 0 and v.get("nearBar") is False
            for v in effects
        ):
            text = "At least one required pooled contrast points clearly in the opposite direction."
        else:
            text = "The pooled intervals leave the four-part prediction unresolved."
    else:
        text = (
            "Earned-rise evidence is descriptive."
            if gate == "weak"
            else "Earned-rise contrasts are unavailable under CW."
        )
    return (
        "TP74-chat",
        "Do PRIDE and Respect differ between earned and unearned rises in chat?",
        values,
        "The analyst predicts earned above unearned and unearned above no rise for PRIDE and Respect.",
        text,
        "A reader judges earning and visibility from a short situation. The two remaining sources require separate comparisons.",
    )


def land(card):
    h, r, t = verified(card)
    card = card.removesuffix("-resume").removesuffix("-late")
    name, q, estimate, bar, verdict, limit = record(card, r["source"], t)
    path = PUBLIC / f"readers-{name.lower()}-2026-11.json"
    day = (
        datetime.fromisoformat(r["at"])
        .astimezone(ZoneInfo("America/Los_Angeles"))
        .date()
        .isoformat()
    )
    ident = "E-" + name.upper() + "-" + day.replace("-", "")
    put(
        path,
        {
            "card": name,
            "sourceReceiptPin": h,
            "registrationPin": r["registration"],
            "comparisonPin": r["comparison"],
            "buildAPin": r["buildA"],
            "buildBPin": r["buildB"],
            "source": r["source"],
            "tables": t,
            "ledger": ident,
            "limit": limit,
        },
    )
    append(
        PUBLIC / "EVIDENCE_LEDGER.jsonl",
        {
            "id": ident,
            "date": day,
            "family": "Round 38 reader measurements",
            "claims": ["P2"],
            "question": q,
            "data": path.as_posix(),
            "estimate": {**estimate, "sourceReceiptPin": h},
            "interval": (
                "Central 95% reference band of 1,000 joint rotations for each eligible measured cell."
                if card == "TP88-discrimination"
                else "2,000 whole-writer resamples of the saved readings. Eligibility and missing intervals are shown in the tables."
            ),
            "bar": bar,
            "verdict": verdict,
            "limit": limit,
        },
    )
    print(name, h, path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "card",
        choices=(
            "TP82-marks",
            "TP82-marks-resume",
            "TP84-marks",
            "TP84-marks-late",
            "TP77-event-ratings",
            "TP77-event-ratings-late",
            "TP77-forum-sentences",
            "TP88-discrimination-resume",
            "TP88-discrimination",
            "TP67-agency-prefix",
            "TP74-chat-prefix",
            "DU-standing-inputs",
            "TP77-standing-extension",
            "TP88-bw",
        ),
    )
    land(parser.parse_args().card)
