"""Counted W operations for Round 48. No generation or raw audio reads."""

import word_table_lane as lane
import r48_lock as lock


def prior(root, name):
    reg = lane.read(root / "registration.json")
    assert reg["prior"] == lane.pin(root / "prior.json")
    f = root.parents[1] / "r47/dec28a/results" / (name + ".json")
    pin = lane.pin(f)
    assert pin == lane.read(root / "prior.json")[name]
    v = lane.read(f)
    assert v["identity"] == "r47/dec28a" and v["unit"] == name
    assert v["plan"] == lane.pin(f.parents[1] / v["block"] / "plan.json")
    return v["result"], pin


def compute(w, root, name, check):
    import r47_voice

    if name == "TP283-bind":
        old, pin = prior(root, "TP277-bind")
        result = r47_voice.bind(root, check, lambda i: print("wave", i, flush=True))
        for key in ("first", "extension", "frames", "shape", "sources"):
            assert result[key] == old[key]
        return dict(bank=result, receipt=pin, rawDecodes=0, localWavLM=False)
    if name in {"TP281-bind", "TP284-bind", "TP285-bind"}:
        tags = {"TP281-bind": ["TP276-rooms-w", "TP278-bind"],
                "TP284-bind": ["TP275-bind", "TP275-panels"],
                "TP285-bind": ["TP276-bind", "TP276-rooms-w", "TP278-bind",
                               "TP276-deep", "TP278-deep"]}[name]
        refs = {}
        for tag in tags:
            check()
            data, pin = prior(root, tag)
            refs[tag] = pin
            if tag.endswith("deep"):
                assert data["n"] == 1000 and data["total"] == (
                    [0, 0, 993] if tag == "TP276-deep" else [0, 21, 0, 1000])
        return dict(receipts=refs, scope="W inputs only", crossHostRows=0, d4=False)
    if name in {"TP283-cal", "TP283-deep"}:
        from r48_voice import calibrate
        assert lane.read(root / "results/TP283-bind.json")["result"]["bank"]["eligible"]
        return calibrate(root, check, deep=name == "TP283-deep")
    if name in {"TP284-cal", "TP284-deep"}:
        from r48_rater import calibrate
        assert (root / "results/TP284-bind.json").is_file()
        return calibrate(root, check, deep=name == "TP284-deep")
    if name in {"TP283-carrier-killcheck", "TP283-ext-speaker"}:
        from r48_carrier import run
        return run(root, check, extension=name.endswith("speaker"))
    if name == "TP281-twolayer":
        from r48_two import wiki
        return wiki(root, check)
    if name == "TP285-reactions":
        from r48_reaction import workstation
        return workstation(root, check)
    if name == "TP285-transfer":
        from r48_transfer import run
        return run(root, check)
    if name == "TP285-7encoder-transfer":
        from r48_joint import run
        return run(root, check)
    raise ValueError(name)
