"""Reports from the checked third-block aggregates. No participant records are inputs."""

from week_second_block_reports import PRIVATE, SUPPORT, WAVES, reviewed

FOLDER = "docs/exchange/r39/block-03/"
SOURCE = FOLDER + "closure.json"
CLOSURE = "c16a0709fbbd4217c3c290b36840e2a0f9e1b97d9d67898283aeb413974551e2"
EVENTS = "Crowd-enVENT, recalled event reports (CC BY 4.0)."
PILOT = "EmpatheticDialogues (CC BY-NC 4.0, research only) and Crowd-enVENT (CC BY 4.0)."


def interval(cell, key="estimate", low="ci_lo", high="ci_hi"):
    if cell[key] is None:
        return "unavailable"
    return f"{cell[key]:.3f} [{cell[low]:.3f}, {cell[high]:.3f}]"


def reports(store, report):
    if SOURCE not in store.files(FOLDER):
        return
    close = reviewed(store, SOURCE, CLOSURE)

    def make(code, question, guess, source, size, table, state, finding, limit, paths=()):
        return report("R39-" + code, "2026-11-30", question, guess, source, size,
                      table, state, finding, limit, PRIVATE, [*paths, SOURCE])

    for key, meta in close["cards"].items():
        path = FOLDER + "results/" + key + ".json"
        result = reviewed(store, path, meta["aggregatePin"])["result"]
        counts = result["counts"]
        size = f"{counts['texts']:,} texts from {counts['writers']:,} writers."
        limit = result["limit"]
        source_note = "\n\nEvery released cell and its controls are in the linked aggregate. Source receipt SHA-256 " + meta["sourceReceiptPin"] + "."
        if key == "TP101":
            choices = result["parameters"]
            numbers = "\n".join(f"- {name} · wording {row['wording']}, kappa {row['kappa']:.4f}, {row['tier']}." for name, row in choices.items())
            gate = FOLDER + "results/TP101-gate.json"
            reviewed(store, gate, close["gatePin"])
            yield make(key, "Which new questions do the readers answer consistently?",
                       "Apply the registered reader-agreement tiers before expanding a question.", PILOT, size,
                       numbers + source_note, "mixed", "Only the named-loss question qualified for the larger panel. The two calculations agreed.", limit, [path, gate])
        elif key.startswith("TP107"):
            origin = {"TP107a": WAVES, "TP107b": SUPPORT, "TP107c": EVENTS}[key]
            cells = result["tables"]["columns"]
            items = []
            for name, cell in zip(result["ratings"], cells, strict=True):
                match = result["verdicts"][name]
                items.append(f"- {name} · taught correlation {interval(cell, 'r_taught', 'r_taught_lo', 'r_taught_hi')}, "
                             f"rotated upper {cell['band_hi']:.3f}, readability {match['readable']['verdict']}, "
                             f"advantage over fixed {match['taught_beats_fixed']['verdict']}.")
            met = sum(v["readable"]["verdict"] == "met" for v in result["verdicts"].values())
            won = sum(v["taught_beats_fixed"]["verdict"] == "met" for v in result["verdicts"].values())
            tested = sum(v["taught_beats_fixed"]["verdict"] != "void" for v in result["verdicts"].values())
            extra = f" The taught head cleared the advantage test on {won} of {tested} available fixed comparisons." if tested else " This table has no matched fixed comparison."
            yield make(key, "Which writer ratings can a head trained on other writers predict from text?",
                       "The held-out correlation must clear zero and its rotated controls. Compare to each available fixed reading on common rows.",
                       origin, size, "\n".join(items) + source_note, "measured", f"{met} of {len(cells)} ratings cleared the readability criterion." + extra, limit, [path])
        elif key == "TP94a":
            items = []
            for group in result["tables"].values():
                for cell in group["result"]["pairs"]:
                    pair = group["readings"][cell["j"]] + "/" + group["ratings"][cell["q"]]
                    items.append(f"- {pair} · {interval(cell, 'own', 'own_lo', 'own_hi')} on {cell['n']:,} rows, {group['verdicts'][pair]['verdict']}.")
            yield make(key, "Do frozen readings match the corresponding ratings across people and waves?",
                       "FEAR, SADNESS, RAGE and the worry score should each clear the registered own-rating comparison.", WAVES, size,
                       "\n".join(items) + source_note, "met", "All four primary own-rating pairs cleared. The PLAY/happiness comparison missed.", limit, [path])
        elif key == "TP94bcde":
            for suffix, description, guess, blocks, disposition, finding in (
                ("b", "Do changes in a person's texts track changes in her ratings?",
                 "FEAR, SADNESS and worry should clear; RAGE was expected to remain undecided.", ["change"], "mixed",
                 "FEAR, SADNESS, worry and RAGE all cleared. RAGE tracked anger more clearly than predicted."),
                ("c", "Do changes forecast the next change within the same person?",
                 "The corrected lag interval should fit inside ±0.10.", ["lagged_diff_eiv", "lagged_held", "lagged_held_eiv"], "mixed",
                 "The result depended on the assumed reliability. The corrected worry lag was unavailable at 0.6 and undecided at 0.8. The earlier-rating-held comparison is descriptive."),
                ("d", "How repeatable is the part of the rating left after accounting for the reading?",
                 "Report residual and rating repeatability and the registered difference.", ["resid_icc", "rating_icc", "drop"], "measured",
                 "For worry, residual repeatability was .387 and rating repeatability was .257. The operator's rating-minus-residual difference was −.130."),
                ("e", "How closely do the long and short texts of a wave agree?",
                 "Describe the two-text reliability and implied ceiling.", ["two_text", "rel_mean2", "level_ceiling"], "measured",
                 "Across 3,237 long/short pairs the worry readings correlated .437. The two-text mean reliability was .608."),
            ):
                items = []
                for label, group in result["tables"].items():
                    for index, values in group["result"]["pairs"].items():
                        j, q = map(int, index.split(","))
                        name = group["readings"][j] + "/" + group["ratings"][q]
                        numbers = ", ".join(f"{block} {interval(values[block])}" for block in blocks)
                        items.append(f"- {label}, {name} · {numbers}.")
                yield make("TP94" + suffix, description, guess, WAVES, size, "\n".join(items) + source_note, disposition, finding, limit, [path])

    for key, job in close["jobs"].items():
        origin = WAVES if key == "Q40" else "Sznycer et al., published supplementary pride items."
        numbers = " ".join(f"{arm} supplied {row['valid']:,}/{row['rows']:,} valid answers in {row['activeSeconds']:.1f} active seconds." for arm, row in job["arms"].items())
        yield make(key, "How many registered items received valid answers from each reader?", "Score the bound roster with each registered reader.",
                   origin, f"{job['rows']:,} distinct items.", numbers, "complete", numbers, "Coverage alone establishes neither agreement nor accuracy.")

    for name, digest in close["transfers"].items():
        origin = SUPPORT if name.startswith("foundational") else WAVES
        key = "fetch-" + name.removesuffix(".json")
        seconds = close["lanes"]["workstation_cpu"]["units"][key]["seconds"]
        yield make(key, "Was the registered transfer completed intact?", "Match the saved source manifest.", origin, "One registered transfer.",
                   f"Manifest SHA-256 {digest}, elapsed {seconds:.1f} seconds.", "complete", "The transfer matched its registered inputs.", "Transport alone supplies no new measurement.")

    park = close["park"]
    yield make("Q45-block3", "How much filler work was preserved at handoff?", "Preserve each complete response before handing over the GPU.",
               "Blog Authorship Corpus, bound opening sentences.", f"{park['rows']:,} saved responses.", f"Prefix SHA-256 {park['rowsPin']}.",
               "parked", "55,558 responses were preserved at the verified cooperative release.", "This is coverage only.")
