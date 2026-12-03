"""Check TP105(a)'s author-count prerequisite against the completed Q45 marks."""

import gzip
import json

import word_table_lane as lane
from day_need import validate
from rapid_gpu import require_pin


def author_counts(groups, answers, check):
    seen = set()
    authors = enough = enough_events = valid = total = 0
    for group in groups:
        check()
        if not 0 < len(group) <= 200:
            raise ValueError("Q45 author outside the registered opening cap")
        n_valid = n_events = 0
        for identifier in group:
            row = next(answers, None)
            if row is None or identifier in seen or row["id"] != identifier:
                raise ValueError("Q45 author order or unique opening differs")
            seen.add(identifier)
            value = row["values"]["B-need"]
            if value is not None:
                if validate(value) is None:
                    raise ValueError("Invalid saved need mark")
                n_valid += 1
                n_events += (value["need"] in ("competence", "respect", "belonging", "body")
                             and value["change"] in ("gain", "loss"))
        enough += n_valid >= 100
        enough_events += n_events >= 100
        authors += 1
        valid += n_valid
        total += len(group)
    if next(answers, None) is not None:
        raise ValueError("Extra Q45 responses")
    return dict(authors=authors, openings=total, valid=valid, authorsWith100= enough,
                authorsWith100SignedFourNeedEvents=enough_events)


def measure(week, card, check):
    job = week / "jobs/Q45"
    order = week / "copies/blog-order.json"
    require_pin(order, "279324d0c42f716ab95b1c2fabc523c582cb6f85fbe577f317e75d131746197c")
    meta = lane.read(order)
    require_pin(order.parent / meta["file"], meta["pin"])
    require_pin(job / "done.json", "ac8c35a33a370e40ffad51eceeb55a28d7f4316d4d44d12fb669c9e09911fb23")
    done = lane.read(job / "done.json")
    require_pin(job / "rows.jsonl", done["rowsPin"])
    with gzip.open(order.parent / meta["file"], "rt", encoding="utf8") as groups, (job / "rows.jsonl").open(encoding="utf8") as rows:
        n = author_counts(map(json.loads, groups), map(json.loads, rows), check)
    if (n["authors"], n["openings"], n["valid"]) != (meta["writers"], done["rows"], done["arms"]["B-need"]["valid"]):
        raise ValueError("Author census disagrees with source receipts")
    return dict(card=card, counts=n, control={"matchesOriginalOrderAndTotals": True},
                tables={"authorsRequired": 300, "validAnswersRequired": 100, "countGateMet": n["authorsWith100"] >= 300},
                limit="This counts valid need-mark answers including none. The four-need signed-event count is descriptive. The slopes replay remains unresolved; no slope or share is estimated.")
