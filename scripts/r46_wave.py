"""Eligible primary analysis dispatch with host-specific inputs and source pins."""

import word_table_lane as lane


def compute(w, root, host, name, check, prior):
    head, tail = name.split("-", 1)
    if name == "TP271-atlas":
        assert host == "W"
        from r46_atlas import run

        return run(root, check)
    if name == "TP273-emogator-wavlm":
        assert host == "W"
        from r46_vocal import run

        return run(w, root, check, prior)
    if head in ("TP268", "TP269") and tail == "human":
        assert host == "B"
        from r46_natural import prepare

        return prepare(w, root, int(head[2:]), check, prior)
    if head == "TP267":
        from r46_panels import compare

        if host == "W":
            assert tail in (
                "habermas",
                "casino",
                "multipref",
                "loud-stress",
                "ext-floor",
            )
            assert prior("TP267-cal")["eligible"]
        else:
            assert tail == "panels" and prior("TP271-bind")["eligible"]
            gate = lane.read(root / "TP267-proof.json")
            assert (
                gate["eligible"]
                and gate["bank"]
                == "5793e65ec6e4e14693eca528e83f19a7a466877683386cc8a3de57c822e8f1d7"
            )
        return compare(w, root, tail, check)
    if head == "TP271":
        if tail == "ext-room":
            assert host == "B"
            from r46_swap import run as swap

            return swap(w, root, check, prior)
        if tail == "private":
            assert host == "W"
            from r46_forums import compare as transfer

            return transfer(w, root, check, prior)
        from r46_text import evaluate

        if tail == "wiki":
            assert host == "W"
            from r46_forums import fixture

            controls = fixture(check)
            result = evaluate(w, root, host, tail, check, prior)
            result["pairedFixture"] = controls
            return result
        return evaluate(w, root, host, tail, check, prior)
    if name == "TP270-basins":
        from r46_geometry import compare

        assert host == "W" and prior("TP270-extract")["eligible"]
        return compare(w, root, check, prior)
    if name == "TP272-ext-prefix":
        from r46_prefix import run

        assert host == "W" and prior("TP272-cal")["eligible"]
        return run(check)
    if name == "TP270-extract":
        from r46_audio import extract

        assert host == "W" and prior("TP270-bind")["eligible"]
        return extract(w, root, check)
    raise ValueError("No admitted operator for " + name)
