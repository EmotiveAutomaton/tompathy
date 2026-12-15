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
