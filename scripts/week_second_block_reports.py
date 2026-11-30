"""File the second block from its hash-bound, aggregate-only closure."""

import hashlib
import json


FOLDER = "docs/exchange/r39/block-02/"
SOURCE = FOLDER + "closure.json"
CLOSURE = "607362bad573587c27886e8215841befc31f5df677231324c384ee00df0c250d"
SUPPORT = "Foundational Tests of the Need-Support Model, OSF uxneu, CC0."
WAVES = "Real World Worry Waves, OSF 9b85r, CC BY 4.0."
EVENTS = "EmpatheticDialogues (CC BY-NC 4.0, research only) and Crowd-enVENT (CC BY 4.0)."
PRIVATE = "Only aggregate tables are released. Text, responses and participant identifiers remain private."


def reviewed(store, file, pin):
    raw = store.read(file).replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError("Block 2 aggregate differs: " + file)
    return json.loads(raw)


def reports(store, report):
    if SOURCE not in store.files(FOLDER):
        return
    close = reviewed(store, SOURCE, CLOSURE)

    def make(code, question, prediction, origin, size, quantities, outcome, headline, limit, paths=()):
        return report("R39-" + code, "2026-11-29", question, prediction, origin, size,
                      quantities, outcome, headline, limit, PRIVATE, [*paths, SOURCE])

    cards = {
        "TP92a": ("Do need readings distinguish the writer’s corresponding need ratings?",
                  "Belonging should clear its rotated band and cross row. The competence margin should be within ±0.10.",
                  SUPPORT, "1,104 episodes from 1,104 writers.", "mixed",
                  "For relatedness balance, Belonging correlated .240 with the writer’s rating. The rotated upper bound was .179 and the own-row margin was .112. Both registered balance comparisons met their criteria. Belonging also cleared on satisfaction and missed on frustration."),
        "TP92c": ("Does the promotion prompt shift SEEKING relative to FEAR?",
                  "SEEKING less FEAR should be higher under promotion than prevention.", SUPPORT,
                  "299 promotion and 302 prevention episodes in three study strata.", "met",
                  "The study-adjusted difference in SEEKING less FEAR was .02405, with a 95% writer interval of [.01239, .03665]."),
        "TP92d": ("Do the frozen channels distinguish the writer’s retrospective mood ratings?",
                  "Compare each registered channel with its matching mood and its controls.", SUPPORT,
                  "396 episodes with mood ratings in a source of 1,104 writers.", "mixed",
                  "SADNESS cleared its comparison at .175 [.082, .273]. FEAR and RAGE were undecided. PLAY was .095 [−.004, .190], below its .124 rotated upper bound."),
        "TP82": ("Do channel readings distinguish the needs marked in the reports?",
                 "Compare marked need groups within the registered emotion-word controls.", EVENTS,
                 "24,850 chat situations from 810 writers and 6,600 recalled events from 2,379 writers.", "measured",
                 "PRIDE was higher for marked competence than respect. The word-adjusted difference was .206 [.124, .287] in chat and .340 [.229, .447] in events. Both calculations agreed."),
        "TP84": ("Do the marked needs explain variation among loss reports?",
                 "Compare registered loss groups on their original outcomes, respecting word coverage.", EVENTS,
                 "2,827 assigned-loss chat reports from 399 writers and 469 assigned-loss events from 427 writers. Landed-loss panels are reported separately.", "undecided",
                 "The primary pooled chat comparison stayed undecided because some needs lacked comparisons across all assigned emotion words. The two builds agreed on the released tables."),
        "TP75-prefix": ("How often do readers B and W agree on saved blog sentences?",
                 "Assess each field using the original reader-agreement thresholds.",
                 "Blog Authorship Corpus, original frozen opening roster.",
                 "31,476 saved W sentences, 31,475 jointly valid, 195 contributing authors. The original roster covered 10,000 openings from 500 authors.", "mixed",
                 "Kappa was .610 [.599, .621] for change, .573 [.563, .584] for timing and .484 [.473, .495] for whose perspective. Intervals resample authors."),
    }
    for key, (question, prediction, origin, size, outcome, headline) in cards.items():
        meta = close["cards"][key]
        file = FOLDER + "results/" + key + ".json"
        result = reviewed(store, file, meta["aggregatePin"])
        limit = result.get("result", {}).get("limit", "The prefix measures agreement. The worry and looking-ahead comparison remains open.")
        quantities = headline + "\n\nThe linked JSON contains all released cells, controls and intervals. The source receipt SHA-256 is `" + meta["sourceReceiptPin"] + "`."
        yield make(key, question, prediction, origin, size, quantities, outcome, headline, limit, [file])

    for key, job in close["jobs"].items():
        origin = SUPPORT if "support" in key else WAVES
        if "arms" in job:
            counts = " ".join(f"{arm} supplied {v['valid']:,} valid answers on {v['rows']:,} rows."
                              for arm, v in job["arms"].items())
        else:
            counts = f"All {job['rows']:,} rows had saved frozen scores in {job['batches']} hash-verified batches."
        yield make(key, "How many registered texts received usable scores?", "Cover the signed source roster.",
                   origin, f"{job['rows']:,} texts.", counts, "complete", counts,
                   "Coverage alone establishes neither agreement nor prediction.")

    for key, (origin, headline) in {
        "source-foundational-need-support": (SUPPORT, "1,104 distinct writers each supplied one episode across the two pooled releases (601 and 503)."),
        "source-real-world-worry-waves": (WAVES, "The source supplied 3,456 long texts, 3,237 short texts and 606 events. All 1,152 writers had six texts before language screening. The screen excluded 219."),
        "source-sznycer-pride-shame-si": ("Sznycer and colleagues’ released supplementary statistics.", "25 distinct pride items bound 400 published cells across 16 countries. Individual sample sizes are unavailable here."),
    }.items():
        yield make(key + "-bound", "Did the source retry bind the registered roster?",
                   "Require a unique and hash-bound study roster.", origin, headline,
                   "Receipt SHA-256 `" + close["sources"][key]["receiptPin"] + "`.", "bound", headline,
                   "Source binding establishes the analysis roster only.")

    for key, error in close["errors"].items():
        replay = key.startswith("replay-")
        gate = key == "card-TP101"
        statement = ("The pinned numerical replay spent its cross-block retry. Dependent figures remain unavailable."
                     if replay else "The agreement worker stopped before estimating the gate. The block-three registration binds the repaired import."
                     if gate else "PLAY versus reported pleasantness gave Spearman −.00944 across 6,600 events. All ten saved channel ranks matched their bound vectors and heads. The required control did not clear; the scientific comparison has no verdict.")
        yield make(key + "-block2-hold", "Did the registered input or operator check clear?",
                   "The applicable check must pass before interpreting this card.",
                   "Supplied deterministic operator table." if replay else EVENTS,
                   "One registered replay." if replay else "1,500 pilot reports." if gate else "6,600 events from 2,379 writers.",
                   error, "stopped" if gate else "held", statement, "The stop provides no estimate for the dependent scientific question.")

    for key in ("prepare-carry", "upload-carry"):
        worker = close["lanes"]["workstation_cpu"]["units"][key]
        yield make(key, "Were the registered carry inputs prepared and delivered intact?",
                   "Bind the transfer to the original stored artifacts.", EVENTS,
                   f"{close['transfer']['verifiedFiles']} files.", f"The unit took {worker['seconds']:.1f} seconds. Manifest SHA-256 `{close['transfer']['manifest']}`.",
                   "complete", "The saved inputs matched their hashes.", "Preparation and transport supply no new measurements.")
