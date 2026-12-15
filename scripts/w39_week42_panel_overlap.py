"""Describe paired availability and exact eight-field agreement in the completed Q82 sources."""

from w39_week42_lead import answer_panel


def overlap(first, second):
    if list(first) != list(second):
        raise ValueError("Reader orders differ")
    counts = dict(both=0, firstOnly=0, secondOnly=0, neither=0, equalVectors=0)
    for key, a in first.items():
        b = second[key]
        usable = (a[0] is not None, b[0] is not None)
        counts[{(True, True): "both", (True, False): "firstOnly",
                (False, True): "secondOnly", (False, False): "neither"}[usable]] += 1
        if all(usable) and a == b:
            counts["equalVectors"] += 1
    return counts


def measure(week, check):
    combined, pins = answer_panel(week, "Q82", 49812)
    ordered = list(combined)
    start = 0
    panels = {}
    sources = {"Q82": pins}
    for job, count in (("G49", 2779), ("G50", 8832), ("G51", 11919), ("G52", 26282)):
        check()
        first, sources[job] = answer_panel(week, job, count)
        keys = ordered[start:start + count]
        panels[job] = overlap(first, {key: combined[key] for key in keys})
        start += count
    return {"panels": panels, "pins": sources}


def q83(week, check):
    import numpy as np
    from w39_week42_parent_pairs import signed
    from w39_week42_rosters import sentence_sample

    combined, pins = answer_panel(week, "Q83", 37486)
    ordered = list(combined)
    offset = 0
    panels = {}
    sources = {"Q83": pins}
    for job, count in (("G54", 6693), ("G55", 24850), ("G56", 2943), ("G57", 49395)):
        check()
        first, sources[job] = answer_panel(week, job, count)
        if job == "G57":
            rows = sentence_sample([{"id": key} for key in first])
            first = {row["id"]: first[row["id"]] for row in rows}
        keys = ordered[offset:offset + len(first)]
        second = {key: combined[key] for key in keys}
        stats = overlap(first, second)
        a, b = [signed(np.asarray(list(panel.values()), dtype=float)) for panel in (first, second)]
        valid = np.isfinite(a) & np.isfinite(b)
        if valid.sum() != stats["both"]:
            raise ValueError("Complete-answer and signed-pleasantness counts differ")
        stats["signedTextCorrelation"] = float(np.corrcoef(a[valid], b[valid])[0, 1])
        panels[job] = stats
        offset += len(keys)
    if offset != len(ordered):
        raise ValueError("Incomplete paired second-reader panel")
    return {"unit": "TP181-Q83-coverage", "panels": panels, "pins": sources,
            "limit": "These are text-level comparisons of two readers. A common missing answer or agreement cannot establish accuracy against the writer."}
