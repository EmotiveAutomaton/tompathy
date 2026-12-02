"""Render Block 8 reports from the verified aggregate outputs."""
from r48_reports import table
from week_second_block_reports import EVENTS, PRIVATE, SUPPORT, reviewed
from week_seventh_block_reports import atlas
from week_sixth_block_reports import figures

FOLDER = "docs/exchange/r39/block-08/"
SOURCE = FOLDER + "closure.json"
PIN = "e739dea5ba871e7ab1a05e369e4a5e4c7942831ef469384d639450dc145c58c8"


def reports(store, report):
    if SOURCE not in store.files(FOLDER):
        return
    close = reviewed(store, SOURCE, PIN)
    for task in ("prepare", "upload"):
        key = task + "-isear-agreement"
        transfer = task == "upload"
        yield report("R39-" + key, "2026-12-02", "Did the paired ISEAR input reach its registered checkpoint?",
                     "Preserve the two readers’ saved labels and respondent clusters.",
                     "ISEAR, noncommercial research.", "21,247 sentences in 7,666 reports from 1,096 respondents.",
                     "The numeric file and its manifest matched on both machines." if transfer else
                     "The preparation preserved 21,247 paired positions and both original reader receipt hashes.",
                     "transferred" if transfer else "prepared", "The paired comparison input is verified.",
                     "Preparation and transfer measure input coverage.", PRIVATE, [SOURCE])
    for card, pin in close["aggregatePins"].items():
        path = FOLDER + "results/" + card + ".json"
        package = reviewed(store, path, pin)
        if package["hashes"] != close["artifacts"][card]:
            raise ValueError("Block 8 source pins differ")
        r = package["result"]
        t = r["tables"]
        if card == "TP77-isear":
            q = "How consistently do B and W mark a change, its timing and whose situation changed?"
            pred = "Apply the standing kappa thresholds using 2,000 respondent resamples."
            origin = "ISEAR, noncommercial research."
            size = "21,247 sentences in 7,666 reports from 1,096 respondents."
            numbers = table(["Field", "Jointly valid", "Kappa", "95% interval", "Resamples", "Standing"],
                            [[k, v["independent"]["jointlyValid"], v["primary"]["value"], v["primary"]["interval"],
                              v["primary"]["validDraws"], v["independent"]["CW"]] for k,v in t.items()])
            headline = "All three agreement estimates were weak under the registered rule."
            verdict = "weak"
        elif card == "TP109-support-items":
            q = "How do text readings relate to individual need and affect ratings?"
            pred = "Report each registered correlation, writer interval and applicable rotation band."
            origin = SUPPORT
            size = "1,104 writers rated 18 need items. The nine affect items had 396 writers each."
            numbers = atlas(t)
            headline = "The atlas contains 459 descriptive correlations across 27 items and 17 readings."
            verdict = "descriptive"
        elif card == "TP110-TP100-agreed":
            q = "Does the chat-trained need rule transfer on events where B and W agree?"
            pred = "Compare each disposition with the original B and W results."
            origin = EVENTS
            size = "6,976 agreed chat reports and 2,265 agreed events, before channel-specific exclusions."
            numbers = "\n".join("- " + line for line in figures("TP100-events", t))
            numbers += "\n\n" + table(["Channel", "Agreed", "Primary B", "Primary W"],
                  [[k.split("/")[-1],v["disposition"],v["primaryDispositions"]["B"],v["primaryDispositions"]["W"]] for k,v in t.items()])
            headline = "Seven channels retained a several-needs result. RAGE was undecided and SADNESS showed no need gain."
            verdict = "descriptive"
        else:
            raise ValueError("Unexpected Block 8 result")
        yield report("R39-"+card, "2026-12-02", q, pred, origin, size, numbers, verdict, headline,
                     r["limit"], PRIVATE, [path,SOURCE])
