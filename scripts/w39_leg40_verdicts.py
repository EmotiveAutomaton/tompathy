"""Tabulate TP114 and TP115's registered cross-source decisions from the filed cells."""


def masked_verdicts(events, stories):
    out = {}
    for ch in sorted({key.split("/")[1] for key in events | stories}):
        main = [
            [src.get(role + "/" + ch) for role in ("B", "W")]
            for src in (events, stories)
        ]
        all_cells = [
            v
            for src in (events, stories)
            for role in ("B", "W", "agreed")
            if (v := src.get(role + "/" + ch))
        ]
        several = any(
            all(v and v.get("verdict", {}).get("word") == "met" for v in pair)
            for pair in main
        )
        lost = any(v.get("verdict", {}).get("word") == "missed" for v in all_cells)
        one = all(v and v["call"] == "one as well" for pair in main for v in pair)
        out[ch] = (
            "several" if several and not lost else "one key" if one else "could not say"
        )
    return out
