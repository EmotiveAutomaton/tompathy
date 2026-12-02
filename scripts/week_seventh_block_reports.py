"""Render the receipt-bound Block 7 results and workstation coverage."""

from r48_reports import table
from week_second_block_reports import EVENTS, PRIVATE, SUPPORT, WAVES, reviewed
from week_sixth_block_reports import figures

FOLDER = "docs/exchange/r39/block-07/"
SOURCE = FOLDER + "closure.json"
PIN = "d304c9791f79d238d496c43ebb617862cacb9f40284c18da6c3c133737a5f3b5"


def atlas(t):
    rows = []
    for arm, names in (("frozen", t["readings"]), ("worry", ["worry scalar"])):
        for p in t[arm]["pairs"]:
            rows.append([names[p["j"]], t["ratings"][p["q"]], p["n"], p["own"],
                         [p["own_lo"], p["own_hi"]], [p["band_lo"], p["band_hi"]]
                         if p["n_rot"] else "—", p["pct"] if p["n_rot"] else "—"])
    return table(["Reading", "Writer rating", "Texts", "Spearman rho", "95% writer interval",
                  "Rotated band", "Fraction of rotations below estimate"], rows)


def reports(store, report):
    if SOURCE not in store.files(FOLDER):
        return
    closure = reviewed(store, SOURCE, PIN)
    for card, pin in closure["aggregatePins"].items():
        path = FOLDER + "results/" + card + ".json"
        package = reviewed(store, path, pin)
        r = package["result"]
        if package["hashes"] != closure["cards"][card] or r["card"] != card:
            raise ValueError("Block 7 source differs")
        t = r["tables"]
        if card.startswith("TP109-"):
            waves = card == "TP109-waves-scales"
            question = "How do the 17 text readings correlate with nine ratings from the writers?"
            prediction = "Descriptive atlas with writer-resampled intervals and 1,000 rotations for the linear heads."
            size = f"{r['counts']['texts']:,} texts from {r['counts']['writers']:,} writers."
            source = WAVES if waves else SUPPORT
            headline = ("Worry score and rated worry correlated .514 [.493, .534]." if waves else
                        "Worry score and autonomy satisfaction correlated −.259 [−.314, −.201].")
            numbers = atlas(t)
        else:
            numbers = "\n".join("- " + line for line in figures("TP100-events", t))
            if card == "TP100-stories":
                question = "Does the chat-trained channel rule transfer to changed sentences in recalled stories?"
                prediction = "Compare the event dispositions on the nine shared channels and describe all ten story heads."
                source = "EmpatheticDialogues (CC BY-NC 4.0, research only) and Hippocorpus V3 recalled stories. The held story release states no dataset licence."
                size = "25,910 of 49,395 story sentences marked as changed, from 2,654 writers. B supplied 25,889 valid need marks and W supplied 25,906."
                headline = "Several needs improved ten of ten story channels for B and nine for W. B’s RAGE and SADNESS and W’s LUST differed from the event dispositions. SHAME had a story head only."
            else:
                question = "Which event transfer results change when the tag directions are retained?"
                prediction = "Compare each disposition with its primary event row under this single change."
                source = EVENTS
                size = "B trained on 16,739 chat reports and evaluated 4,467 events. W used 17,092 and 4,730."
                headline = "Four of 18 dispositions changed. B’s RAGE and SADNESS gained a several-needs result. B’s and W’s SEEKING lost it."
                flips = [k for k, row in t.items() if row["turnedOver"]]
                if set(flips) != {"B/RAGE", "B/SADNESS", "B/SEEKING", "W/SEEKING"}:
                    raise ValueError("Sensitivity headline differs from primary comparison")
        yield report("R39-" + card, "2026-12-01", question, prediction, source, size,
                     numbers, "descriptive", headline, r["limit"], PRIVATE, [path, SOURCE])
    path = FOLDER + "workstation-completion.json"
    if path not in store.files(FOLDER):
        return
    finished = reviewed(store, path, "aad67bfa0055a4af7c61517ad71be189e8f386d59a8399a27a9ef928713594d0")
    for job, entry in finished["local"].items():
        receipt = entry["receipt"]
        arm = receipt["arms"]["W-sentence"]
        blog = job == "G13r"
        yield report(
            "R39-" + job, "2026-12-01",
            "Did reader W finish the registered sentence roster?",
            "Retain the saved answers and the registered question about change, timing and whose situation changed.",
            "Blog Authorship Corpus, registered opening sentences." if blog else
            "ISEAR, noncommercial research source.",
            "82,548 registered blog sentences." if blog else "21,247 sentences from 7,666 reports.",
            f"The completed segment has {arm['rows']:,} answers, including {arm['valid']:,} valid. "
            f"Reader time was {arm['activeSeconds'] / 3600:.3f} hours. "
            + ("The 52,145 earlier positions and the verified 4,212-row checkpoint within this segment "
               "are included once." if blog else "Every saved answer matched its registered sentence and final output row."),
            "completed", "The entire registered roster has a saved answer.",
            "This is coverage. Reliability requires agreement with the independent reader.",
            PRIVATE, [path],
        )
