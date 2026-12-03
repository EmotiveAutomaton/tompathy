"""File the verified Block 10 study tables and workstation coverage."""

from r48_reports import table
from week_second_block_reports import PRIVATE, WAVES, reviewed
from week_seventh_block_reports import atlas

FOLDER = "docs/exchange/r39/block-10/"
SOURCE = FOLDER + "closure.json"
PIN = "5f5c5d36a47fd8b75c13fdb263131767bdbfb448e8573c9878f2efcfaee9ecd1"


def reports(store, report):
    if SOURCE not in store.files(FOLDER):
        return
    closure = reviewed(store, SOURCE, PIN)
    job = closure["G24"]
    arm = job["receipt"]["arms"]["W-need"]
    assert arm["rows"] == arm["valid"] == job["orderedValid"]
    yield report("R39-G24", "2026-12-03", "Did reader W finish the paired blog-opening roster?",
                 "Use the first 30,000 openings in Q45 order.", "Blog Authorship Corpus.",
                 "The 30,000 registered openings.", f"{arm['valid']:,} of {arm['rows']:,} answers were valid "
                 f"in {arm['activeSeconds']/3600:.3f} active hours. The first 100 took {job['first100']['seconds']:.2f} seconds.",
                 "coverage", "All 30,000 responses were valid in the original order.",
                 "Coverage establishes neither agreement with reader B nor a person's response to an event.",
                 PRIVATE, [SOURCE, "scripts/w39_local_blog_need.py"])
    for card, digest in closure["aggregatePins"].items():
        path = FOLDER + "results/" + card + ".json"
        package = reviewed(store, path, digest)
        r = package["result"]
        if package["hashes"] != closure["artifacts"][card] or r["card"] != card:
            raise ValueError("Block 10 result binding differs")
        n, t = r["counts"], r["tables"]
        size = f"{n['texts']:,} texts from {n['writers']:,} writers."
        if card == "TP109-wave-concern-items":
            question = "How do 17 text readings relate to 12 third-wave concerns?"
            prediction = "Report every reading–rating pair with writer-resampled intervals and applicable rotated bands."
            source, numbers = WAVES, atlas(t)
            most = max(t["worry"]["pairs"], key=lambda p: p["own"])
            label = t["ratings"][most["q"]]
            concern = "the writer's own safety" if label == "safety_own" else label
            headline = (f"The largest worry-scalar correlation among the 12 concerns was with "
                        f"{concern} ({most['own']:.3f} [{most['own_lo']:.3f}, {most['own_hi']:.3f}]). "
                        "All 204 pairs are reported descriptively.")
        else:
            agreed = card.startswith("TP110-")
            chat = card.endswith("-chat")
            source = "EmpatheticDialogues, CC BY-NC 4.0, research only." if chat else "Crowd-enVENT, CC BY 4.0."
            question = ("Do the original dispositions hold on reader-agreed fields?" if agreed else
                        "Do the original dispositions hold when channel weights retain their tag directions?")
            prediction = r["scope"]
            size += f" {n['anxious']:,} met the source's anxiety criterion."
            rows = []
            for label, entry in t.items():
                v = entry["result"]
                rows.append([label, v["n_a"], v["n_b"], v["strat"], [v["strat_lo"], v["strat_hi"]],
                             v["band_hi"], entry["verdict"]["word"],
                             ", ".join(f"{role} {word}" for role, word in entry["primaryVerdicts"].items()),
                             ", ".join(entry["changedFrom"]) or "None"])
            numbers = table(["Contrast", "A", "B", "Adjusted SD difference", "95% writer interval",
                             "Rotated upper bound", "Disposition", "Primary", "Changed from"], rows)
            changes = sum(bool(entry["changedFrom"]) for entry in t.values())
            headline = (f"{changes} of {len(t)} comparison rows changed disposition. "
                        "SADNESS was higher with named loss." +
                        (" The assigned-word SADNESS contrast remained undecided." if chat else ""))
        yield report("R39-"+card, "2026-12-03", question, prediction, source, size, numbers,
                     "descriptive", headline, r["limit"], PRIVATE, [path, SOURCE])
