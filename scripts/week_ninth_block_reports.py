"""Report the Block 9 atlas, shuffle and sensitivity comparisons."""
from r48_reports import table
from week_second_block_reports import PRIVATE, SUPPORT, WAVES, reviewed
from week_seventh_block_reports import atlas

FOLDER = "docs/exchange/r39/block-09/"
SOURCE = FOLDER + "closure.json"
PIN = "623346345d4512e94d1ce54a124a2939d98a0418b588f22e29f241831379e32c"


def reports(store, report):
    if SOURCE not in store.files(FOLDER):
        return
    close = reviewed(store, SOURCE, PIN)
    for card, pin in close["aggregatePins"].items():
        path = FOLDER + "results/" + card + ".json"
        package = reviewed(store, path, pin)
        if package["hashes"] != close["artifacts"][card]:
            raise ValueError("Block 9 evidence changed")
        r = package["result"]
        t = r["tables"]
        question = "How sensitive is the promotion contrast in SEEKING less FEAR?"
        prediction = "Compare with the positive primary result using the original operator and controls."
        source, size = SUPPORT, "601 eligible writers across three studies."
        if card == "TP109-wave-event-impact":
            question = "Which text readings correlate with the impact rating for a wave-three life event?"
            prediction = "Report all 17 correlations, writer-resampled intervals and applicable rotated bands."
            source, size = WAVES, "606 events from 511 writers, including 603 rated events."
            quantities = atlas(t)
            headline = "All 17 reading–impact pairs are filed. Source-wide false-discovery marks remain pending."
        elif card == "TP110-TP92c-shuffles":
            v = t["promotion"]
            quantities = ("Assignments were permuted across eligible writers within each study 200 times, "
                          "using 200 writer resamples per shuffle. " +
                          ", ".join(f"{n} {k}" for k,n in v["counts"].items()) + ".")
            headline = "Five of 200 shuffles met the primary rule (2.5%), below the 10% flag."
        else:
            quantities = table(["Subset","Promotion","Prevention","Stratified difference","95% interval","Disposition"],
                             [[k, v["result"]["n_a"], v["result"]["n_b"], v["result"]["strat"],
                               [v["result"]["strat_lo"],v["result"]["strat_hi"]],v["disposition"]] for k,v in t.items()])
            if card == "TP113-TP92c-length":
                quantities += "\n\nWord count used whitespace-separated tokens. Thirteen eligible texts tied at the 29-word median and were excluded from both subsets."
                headline = "The promotion difference met the rule above the median and was undecided below it."
            elif card == "TP113-TP92c-study":
                headline = "The contrast met the rule in study codes 2 and 3 and was undecided in study code 1."
            else:
                raise ValueError("Unknown Block 9 result")
        yield report("R39-"+card, "2026-12-02", question, prediction, source, size, quantities,
                     "descriptive", headline, r["limit"], PRIVATE, [path,SOURCE])
