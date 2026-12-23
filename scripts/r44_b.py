"""Round 44 Spark CPU only. Split metadata and labels at binding."""


def compute(w, root, unit, check):
    if unit == "TP247-reserve-A":
        from pathlib import Path

        import word_table_lane as lane
        from r44_replication import replicate

        evidence = Path(__file__).with_name("r44-close.json")
        if not evidence.is_file():
            raise ValueError("No filed Round 43 closure")
        return replicate(w, root, check, lane.read(evidence))
    if unit in ("TP246-bind", "TP249-smorgasbord-bind", "TP250-bind"):
        import r44_meetings

        return r44_meetings.bind(w, root, unit, check)
    if unit in ("TP247-bind", "TP248-bind"):
        import r44_text

        return r44_text.bind(w, root, unit, check)
    if unit.endswith(("-cal", "-cal-deep")) and not unit.startswith("TP249"):
        from r44_cal import run
    elif unit.startswith("TP249"):
        from r44_modes import run
    else:
        from r44_test import run
    return run(w, root, unit, check)
