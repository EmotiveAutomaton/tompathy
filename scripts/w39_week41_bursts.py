"""TP135. Reconcile EX1 word spans, then measure pauses at sentence boundaries."""

import gzip
import json
from bisect import bisect_left
from collections import Counter

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin


def inputs(week, check, min_words=5):
    root = week / "week41/inputs"
    proof = lane.read(root / "TP135-source.json")
    path = week.parent / "bench/two-day-ex1-intake/sessions.json"
    require_pin(path, proof["labelRosterPin"])
    require_pin(root / "TP135-alignment.jsonl.gz", proof["alignmentPin"])
    docs = {r["session"]: r for r in lane.read(path)}
    with gzip.open(root / "TP135-alignment.jsonl.gz", "rt", encoding="utf8") as f:
        align = [json.loads(line) for line in f]
    if len(align) != len(docs) or {r["session"] for r in align} != set(docs):
        raise ValueError("Writing label and sentence rosters differ")
    counts = Counter()
    sessions = []
    for i, a in enumerate(align):
        if i % 100 == 0:
            check()
        doc = docs[a["session"]]
        words = doc["words"]
        starts = [w["start"] for w in words]
        seq = []
        previous_word_end = None
        for key, l, r in a["ranges"]:
            first, last = bisect_left(starts, l), bisect_left(starts, r)
            part = words[first:last]
            if any(w["end"] > r for w in part):
                raise ValueError("A sentence split crosses a labelled word")
            own = [w["source"] == "writer" for w in part]
            valid = len(part) >= min_words and sum(own) * 2 >= len(part)
            first_pause = part[0]["logPause"] if part and own[0] else None
            para = bool(
                part
                and previous_word_end is not None
                and "\n" in doc["text"][previous_word_end : part[0]["start"]]
            )
            can_use = bool(
                seq
                and valid
                and seq[-1]["valid"]
                and first_pause is not None
                and np.isfinite(first_pause)
            )
            counts["sentences"] += 1
            counts["candidateBeforeParagraphRule"] += can_use
            counts["paragraphStartsExcluded"] += can_use and para
            counts["eligibleBoundaries"] += can_use and not para
            counts["words"] += len(part)
            seq.append(
                {
                    "id": key,
                    "first": first,
                    "last": last,
                    "valid": valid,
                    "para": para,
                    "log": first_pause,
                    "eligible": can_use and not para,
                }
            )
            if part:
                previous_word_end = part[-1]["end"]
        if sum(s["last"] - s["first"] for s in seq) != len(words):
            raise ValueError("Writing words outside sentence table")
        sessions.append((doc, seq))
    return proof, counts, sessions


def intake(week, check):
    proof, counts, sessions = inputs(week, check)
    eligible = [(d, s) for d, s in sessions if any(x["eligible"] for x in s)]
    return {
        **proof,
        **counts,
        "sessionsWithEligibleBoundary": len(eligible),
        "writersWithEligibleBoundary": len({d["writer"] for d, _ in eligible}),
        "paragraphRule": "Exclude every intervening newline as a paragraph start.",
        "labelLocation": ".local/bench/EX1/sessions",
        "alignedLocation": ".local/bench/two-day-ex1-intake/sessions.json",
    }


def run(week, name, check):
    import op_bursts as op

    if name == "TP135-intake":
        return intake(week, check)
    if name not in (
        "TP135-boundaries",
        "TP135-purity",
        "TP135-thirds",
        "TP155-TP135-three",
    ):
        raise ValueError("Unknown writing unit")
    tst = lane.read(week / "week41/selftests/bursts.json")
    if not tst["passed"] or lane.pin(op.__file__) != tst["sha256"]:
        raise ValueError("The local bursts operator failed its selftest")
    min_words = 3 if name == "TP155-TP135-three" else 5
    proof, counts, sessions = inputs(week, check, min_words)
    folder = week / "week41/verified/Q63"
    receipt = lane.read(folder / "done.json")
    rows, arrays = [], []
    for file, pin in sorted(receipt["batches"].items()):
        check()
        path = folder / "batches" / file
        require_pin(path, pin)
        with np.load(path, allow_pickle=False) as d:
            rows.extend(d["id"].tolist())
            arrays.append(d["x"])
    X = np.concatenate(arrays)
    idx = {key: i for i, key in enumerate(rows)}
    if (
        len(idx) != len(X)
        or len(X) != proof["sentenceRows"]
        or not np.isfinite(X).all()
    ):
        raise ValueError("Q63 vector coverage differs")
    topics = None
    if name == "TP135-purity":
        from op_topics import _kmeans

        _, topics, _ = _kmeans(X, 8, np.random.default_rng(41), 300)
    writers = {w: i for i, w in enumerate(sorted({d["writer"] for d, _ in sessions}))}
    sess, author, pauses, shifts, thirds = [], [], [], [], []
    w_session, w_writer, w_pause, w_topic, w_own, w_first = [], [], [], [], [], []
    for i, (doc, seq) in enumerate(sessions):
        check()
        positions = [idx[s["id"]] for s in seq]
        if not positions:
            continue
        who = writers[doc["writer"]]
        vec = X[positions].astype(float)
        vec -= vec.mean(0)
        norm = np.linalg.norm(vec, axis=1)
        nwords = len(doc["words"])
        for j, s in enumerate(seq):
            if s["eligible"] and norm[j] > 0 and norm[j - 1] > 0:
                sess.append(i)
                author.append(who)
                pauses.append(np.exp(s["log"]))
                shifts.append(
                    1 - np.clip(vec[j] @ vec[j - 1] / (norm[j] * norm[j - 1]), -1, 1)
                )
                thirds.append(
                    min(2, 3 * s["first"] // nwords)
                    if 3 * s["first"] // nwords == 3 * seq[j - 1]["first"] // nwords
                    else -1
                )
            if topics is not None:
                for k in range(s["first"], s["last"]):
                    word = doc["words"][k]
                    w_session.append(i)
                    w_writer.append(who)
                    w_first.append(k == s["first"])
                    w_own.append(word["source"] == "writer")
                    w_pause.append(10 if word["stop"] else 1)
                    w_topic.append(topics[positions[j]])
    if topics is not None:
        result = op.purity(
            w_session,
            w_writer,
            w_pause,
            w_topic,
            w_own,
            reference="strata",
            word_first=w_first,
            seed=41,
        )
    elif name.endswith("thirds"):
        result = {}
        for t in range(3):
            check()
            mask = np.asarray(thirds) == t
            result[str(t + 1)] = op.boundaries(
                *(np.asarray(a)[mask] for a in (sess, author, pauses, shifts)),
                m=0.03,
                seed=41,
            )
    else:
        result = op.boundaries(sess, author, pauses, shifts, m=0.03, seed=41)
    lane.write(week / "cards" / name / "private-operator.json", result)

    def summary(r):
        return {
            k: v
            for k, v in r.items()
            if k
            in {
                "kind",
                "counts",
                "void",
                "reason",
                "m",
                "rho",
                "purity",
                "ref_purity",
                "excess",
                "threshold",
                "thresholds",
                "min_words",
                "lo",
                "hi",
                "band_lo",
                "band_hi",
                "shuffles",
                "reference",
            }
        }

    if name.endswith("thirds"):
        return {
            "descriptive": True,
            "thirds": {k: summary(v) for k, v in result.items()},
        }
    return {
        "descriptive": True,
        "sourcePin": proof["labelRosterPin"],
        "vectorPin": lane.pin(folder / "done.json"),
        "minimumSentenceWords": min_words,
        "operatorPin": tst["sha256"],
        "counts": dict(counts),
        "estimate": summary(result),
        "verdict": None,
        "reason": "Section 6 permits a description only for this 61-writer roster.",
    }
