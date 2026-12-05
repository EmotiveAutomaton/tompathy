"""TP127 source gate. Attribute dated confirmations before matching direct replies."""

import bisect
import gzip
import hashlib
import json
import os
import re
from collections import Counter, defaultdict

import word_table_lane as lane
from w39_leg40 import write
from w39_leg40_sources import RELEASES, STAGE, manifest

RECIPIENT = re.compile(r"\bdelta awarded to\s+(?:\[)?/?u/([a-z0-9_-]+)", re.IGNORECASE)
AUTHORMARK = re.compile(r"(?<![\w/])/?u/[\w-]+|https?://\S+", re.IGNORECASE)
OUTCOME = re.compile(r"\bdelta(?:s|bot)?\b|[∆Δ]|!delta|\bawarded\b", re.IGNORECASE)


def ident(v):
    return (
        v.casefold()
        if isinstance(v, str) and v not in ("", "[deleted]", "[removed]")
        else None
    )


def blind(text, author):
    if (
        not isinstance(text, str)
        or text.strip() in ("", "[deleted]", "[removed]")
        or OUTCOME.search(text)
    ):
        return None
    clean = AUTHORMARK.sub("[reference]", text)
    if re.search(r"(?<!\w)" + re.escape(author) + r"(?!\w)", clean, re.IGNORECASE):
        return None
    return clean


def opaque(label):
    return hashlib.sha256(("TP127:23:" + label).encode()).hexdigest()


def save_private(path, rows):
    temp = path.with_suffix(".partial")
    path.parent.mkdir(parents=True, exist_ok=True)
    with (
        temp.open("wb") as raw,
        gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as z,
    ):
        for row in rows:
            z.write(
                (json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode()
            )
    if path.exists():
        if lane.pin(path) != lane.pin(temp):
            raise ValueError("Existing private matched roster differs")
        temp.unlink()
    else:
        os.replace(temp, path)
    return lane.pin(path)


def source_table(week, check, unit):
    folder = STAGE / RELEASES["TP127-intake"]
    _, files = manifest(folder, check)
    intake = week / "cards/TP127-intake/result.json"
    if lane.read(intake)["markerPin"] != lane.pin(folder / "STAGED.json"):
        raise ValueError("Winning Arguments source differs from its intake")
    op = {
        k: ident(v["op-userID"])
        for k, v in lane.read(files["conversations.json"]).items()
    }
    comments = {}
    direct = defaultdict(list)
    notices = []
    counts = Counter()
    unknown_time = set()
    with files["utterances.jsonl"].open(encoding="utf8") as handle:
        for pos, line in enumerate(handle):
            if pos % 2048 == 0:
                check()
            r = json.loads(line)
            k = r["id"]
            root = r["root"]
            parent = r["reply-to"]
            author = ident(r["user"])
            ts = r["timestamp"]
            dated = type(ts) in (int, float) and ts > 0
            if k in comments:
                raise ValueError("Duplicate utterance ID")
            comments[k] = (root, parent, author, ts if dated else None)
            if (
                parent == root
                and author
                and dated
                and author not in ("deltabot", "automoderator")
                and author != op.get(root)
            ):
                direct[root].append(
                    (ts, k, author, r["meta"].get("success"), r.get("text"))
                )
            if author != "deltabot":
                continue
            counts["botMessages"] += 1
            text = r.get("text") or ""
            if not re.search(r"\bdelta awarded to\b", text, re.IGNORECASE):
                continue
            counts["affirmativeNotices"] += 1
            names = {v.casefold() for v in RECIPIENT.findall(text)}
            if len(names) != 1:
                targets = re.split(r"\bdelta awarded to\b", text, flags=re.IGNORECASE)[
                    1:
                ]
                if (
                    unit == "TP127-prior"
                    and not names
                    and targets
                    and all(
                        re.match(
                            r"\s*/r/[a-z0-9_]+(?=[\s.!)\]]|$)", target, re.IGNORECASE
                        )
                        for target in targets
                    )
                ):
                    counts["explicitCommunityRecipients"] += 1
                    continue
                counts["unresolvedRecipients"] += 1
                continue
            name = names.pop()
            if not dated:
                counts["undatedNotices"] += 1
                unknown_time.add(name)
                continue
            notices.append((ts, k, root, parent, name))
    check()
    history = defaultdict(list)
    awarded = set()
    any_direct_award = set()
    events = set()
    for ts, _, root, parent, name in sorted(notices):
        event = (root, parent, name)
        if event in events:
            continue
        events.add(event)
        history[name].append(ts)
        giver = comments.get(parent)
        if not giver or giver[0] != root or giver[3] is None or giver[3] > ts:
            continue
        target = comments.get(giver[1])
        if (
            not target
            or target[0] != root
            or target[2] != name
            or target[3] is None
            or target[3] > giver[3]
        ):
            continue
        counts["confirmedParentChains"] += 1
        if target[1] == root:
            any_direct_award.add(giver[1])
            if giver[2] and giver[2] == op.get(root):
                awarded.add(giver[1])
    counts["datedDistinctAwards"] = len(events)
    counts["recipientsWithDatedAwards"] = len(history)
    counts["directRepliesAwardedByOP"] = len(awarded)
    return intake, direct, history, awarded, any_direct_award, unknown_time, counts, comments


def measure(week, check, unit="TP127-awards"):
    intake, direct, history, awarded, any_direct_award, unknown_time, counts, _ = source_table(week, check, unit)
    candidates = []
    prior_lookup = {}
    kept = {}
    for root, items in sorted(direct.items()):
        check()
        wins = []
        controls = []
        for order, (ts, k, author, flag, raw) in enumerate(
            sorted(items, key=lambda q: (q[0], q[1]))
        ):
            if author in unknown_time:
                continue
            clean = blind(raw, author)
            if not clean:
                continue
            row = (order, len(clean.split()), k, author, ts)
            if k in awarded and flag == 1:
                wins.append(row)
            elif k not in any_direct_award and flag == 0:
                controls.append(row)
            else:
                continue
            prior_lookup[k] = bisect.bisect_left(history.get(author, []), ts)
            kept[k] = clean
        # Greedy, without replacement. The order of winning comments is fixed by their arrival.
        for win in wins:
            choices = [v for v in controls if v[3] != win[3]]
            if not choices:
                continue
            near = min(
                choices, key=lambda v: (abs(v[0] - win[0]), abs(v[1] - win[1]), v[2])
            )
            controls.remove(near)
            candidates.append(
                (opaque(root + "/" + win[2] + "/" + near[2]), root, win, near)
            )
    chosen = sorted(candidates)[:750]
    counts["eligibleMatchedPairs"] = len(candidates)
    # If a named award cannot be attributed, its prior recipient could be any selected writer.
    qualified = bool(chosen) and not counts["unresolvedRecipients"]
    result = {
        "card": unit,
        "counts": dict(counts),
        "qualified": qualified,
        "sourceReceiptPin": lane.pin(intake),
        "scope": "Prior awards are dated DeltaBot confirmations visible in this release before the argument. Only an OP award confirmed on the direct reply itself is a positive.",
        "reason": "Matched within-release award history is attributable."
        if qualified
        else "A complete attributable history for the proposed sample could not be verified.",
    }
    if qualified:
        texts = []
        private = []
        for pair, root, win, lose in chosen:
            for outcome, item in ((1, win), (0, lose)):
                rank, length, k, author, ts = item
                row_id = opaque(k)
                texts.append({"id": row_id, "text": kept[k]})
                private.append(
                    {
                        "id": row_id,
                        "sourceId": k,
                        "author": author,
                        "conversation": root,
                        "pair": pair,
                        "award": outcome,
                        "earlier": prior_lookup[k],
                        "rank": rank,
                        "words": length,
                        "at": ts,
                    }
                )
        if len({r["id"] for r in texts}) != 2 * len(chosen):
            raise ValueError("A direct reply was matched twice")
        path = week / "leg40/inputs"
        texts.sort(key=lambda r: r["id"])
        text_pin = save_private(path / "tp127-blind.jsonl.gz", texts)
        private_pin = save_private(path / "tp127-pairs.jsonl.gz", private)
        proof = {
            "file": "tp127-blind.jsonl.gz",
            "pin": text_pin,
            "rows": len(texts),
            "pairInfoPin": private_pin,
            "sourcePin": lane.pin(intake),
        }
        write(path / "tp127-blind.json", proof)
        result.update(
            pairs=len(chosen),
            comments=len(texts),
            threads=len({r[1] for r in chosen}),
            withPrior=sum(row["earlier"] > 0 for row in private),
            blindPin=text_pin,
            manifestPin=lane.pin(path / "tp127-blind.json"),
        )
    if unit == "TP127-prior":
        previous = week / "cards/TP127-awards/result.json"
        earlier = lane.read(previous)
        for k in (
            "affirmativeNotices",
            "datedDistinctAwards",
            "confirmedParentChains",
            "directRepliesAwardedByOP",
            "eligibleMatchedPairs",
        ):
            if earlier["counts"][k] != counts[k]:
                raise ValueError("Initial award and matching counts changed")
        if (
            earlier["counts"]["unresolvedRecipients"]
            != counts["explicitCommunityRecipients"] + counts["unresolvedRecipients"]
        ):
            raise ValueError("Exceptional recipient accounting differs")
        result["initialSourceCheckPin"] = lane.pin(previous)
    write(week / "cards" / unit / "result.json", result)
    return 0
