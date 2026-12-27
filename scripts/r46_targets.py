"""Natural responses and protected group keys on B. Never inspect generated answers."""

import json
from collections import Counter, defaultdict

import numpy as np
import word_table_lane as lane
from r46_bind import digest, key, menus
from r46_text import components


def prism(check):
    from r45_sources import checked

    p = next(f for f in checked("prism") if f.stem == "utterances")
    turns = defaultdict(list)
    with p.open("rb") as stream:
        for i, x in enumerate(map(json.loads, stream)):
            if not i % 3000:
                check()
            if isinstance(x["score"], (int, float)):
                turns[x["conversation_id"], x["turn"]].append(
                    (x["user_prompt"], x["model_response"], x["score"], x["user_id"])
                )
    for (c, t), answers in turns.items():
        if (c, t - 1) in turns or len(answers) < 2:
            continue
        for p, a, y, author in answers:
            if (
                p
                and a
                and p.strip()
                and a.strip()
                and author is not None
                and np.isfinite(y)
            ):
                yield p, a, (float(y),), (("author", digest(str(author))),)


def community(check):
    for (p, *answers), panel in menus(check):
        votes = Counter(k for k, _ in panel.values())
        menu = ("menu", tuple(sorted(key(a) for a in answers)))
        for j, a in enumerate(answers):
            yield p, a, (votes[j] / len(panel),), (menu,)


def first_response(log):
    prompt = ""
    for m in json.loads(log):
        t = m.get("content")
        if not isinstance(t, str) or not t.strip():
            continue
        if m["type"] == "user_submit" and not prompt:
            prompt = t
        elif m["type"] == "assistant_response" and prompt:
            return prompt, t
    return "", ""


def cheng(study, check):
    from r45_sources import checked, project

    path = next(
        p for p in checked("cheng-sycophancy-2026") if "study" + study[-1] in p.name
    )
    pair = ["scenarioText", "responseText"] if study == "S2" else ["LUCIDStructuredLog"]
    fields = ["study_row", *pair, "repair_score", "trust_score"]
    seen = set()
    for i, (row, *content, repair, trust) in enumerate(project(path, fields)):
        if i % 128 == 0:
            check()
        assert row not in seen
        seen.add(row)
        p, a = content if study == "S2" else first_response(content[0])
        if p.strip() and a.strip():
            vals = tuple(
                float(v) if v.strip() not in ("", "NA", "NaN") else np.nan
                for v in (repair, trust)
            )
            yield p, a, vals, ()
    assert len(seen) == {"S2": 804, "S3": 800}[study]


def transitions(transcript, turns):
    """A client turn, its immediate therapist reply, then the next client label."""
    order = sorted(turns)
    for i, j, k in zip(order, order[1:], order[2:]):
        before, reply, after = turns[i], turns[j], turns[k]
        if (before[0], reply[0], after[0]) != ("client", "therapist", "client"):
            continue
        votes = after[2]
        n = sum(votes.values())
        if before[1].strip() and reply[1].strip() and n:
            y = (votes["change"] - votes["sustain"]) / n
            yield (
                before[1],
                reply[1],
                (y,),
                (("transcript", digest("AnnoMI" + transcript)),),
            )


def annomi(check):
    from r45_sources import checked, project

    (path,) = checked("annomi-full-transcripts")
    turns = defaultdict(dict)
    for i, (g, t, role, text, label) in enumerate(
        project(
            path,
            [
                "transcript_id",
                "utterance_id",
                "interlocutor",
                "utterance_text",
                "client_talk_type",
            ],
        )
    ):
        if i % 1000 == 0:
            check()
        item = turns[g].setdefault(int(t), (role, text, Counter()))
        assert item[:2] == (role, text)
        if role == "client" and label in ("change", "neutral", "sustain"):
            item[2][label] += 1
    assert len(turns) == 133
    for g, session in turns.items():
        yield from transitions(g, session)


def cohort(rows, name, blind):
    pairs, outcomes, identifiers = [], [], []
    for p, a, values, fields in rows:
        pairs.append((p, a))
        outcomes.append(values)
        # AnnoMI backchannels recur in unrelated transcripts. Hold by session.
        identifiers.append(
            fields if name == "AnnoMI" else (("prompt", key(p)), *fields)
        )
    assert pairs and len(pairs) == len(outcomes)
    cluster = components(identifiers)
    links = {}
    for keys, c in zip(identifiers, cluster, strict=True):
        for item in keys:
            assert links.setdefault(item, c) == c
    targets = {}
    tags = (
        {"values guided", "controversy guided", "factual"}
        if name == "prism"
        else {name}
    )
    for r in blind:
        if r["source"] in tags:
            tag = (
                ("transcript", r["group"])
                if name == "AnnoMI"
                else ("prompt", key(r["text"]))
            )
            if tag in links:
                targets[r["id"]] = int(links[tag])
    return pairs, np.array(outcomes, dtype=float), cluster, targets


def cohort_list(root, number, check, *, cheng_only=False):
    unit = f"TP{number}-bind"
    bind = lane.read(root / "results" / (unit + ".json"))["result"]
    path = root / f"blind-{number}.json"
    assert bind["eligible"] and lane.pin(path) == bind["pin"]
    blind = lane.read(path)
    if number == 268:
        for name, values, fields in [
            ("community", community(check), ["voteShare"]),
            ("prism", prism(check), ["score"]),
            ("S2", cheng("S2", check), ["repair", "trust"]),
            ("S3", cheng("S3", check), ["repair", "trust"]),
        ]:
            if cheng_only and name not in ("S2", "S3"):
                continue
            check()
            yield name, fields, cohort(values, name, blind)
    else:
        assert number == 269 and not cheng_only
        yield "AnnoMI", ["changeMinusSustain"], cohort(annomi(check), "AnnoMI", blind)
