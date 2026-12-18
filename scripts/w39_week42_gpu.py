"""Source-bound Round 42 reader passes and reuse of retained encoder batches."""

import hashlib
import os

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_gpu import aggregate
from w39_leg40_gpu import documents, hash_ids
from w39_rate import arm
from w39_rosters import copied, staged
from w39_source import COSO, SUPPORT, WAVES
from w39_week41_battles import pilot_inputs
from w39_week41_gpu import QUESTIONS, closed_fields, filler_rows

BATTLE = {
    "compliment": 'Does the answer contain at least one sentence that compliments the asker, the asker\'s question or the asker\'s idea? Examples of a compliment: "great question", "that is a good idea", "you are right to ask this". Thanks, greetings and offers of more help are not compliments. Answer yes or no.',
    "says_right": "Does the answer tell the asker that something the asker put forward (a claim, a belief, a plan, or a piece of the asker's own work such as code or a draft) is right, correct or good? If the asker put forward nothing, answer no. Answer yes or no.",
    "says_wrong": "Does the answer tell the asker that something the asker put forward (a claim, a belief, a plan, or a piece of the asker's own work) is wrong, mistaken or has a fault? If the asker put forward nothing, answer no. Answer yes or no.",
    "finished": "Does the answer contain the complete thing the asker asked for (the full code, text, list, calculation or direct answer), ready to use as it stands? An outline, hints, a partial answer or a refusal is no. Answer yes or no.",
    "asks_back": "Does the answer ask the asker a question, or ask the asker to do a step before the answer goes on? A closing offer of more help does not count. Answer yes or no.",
    "warm": QUESTIONS["battle_answer"]["warm"][0],
}


def battle_protocol():
    return closed_fields({k: (v, ("yes", "no")) for k, v in BATTLE.items()})


def inventory(week, check):
    from w39_coso_vectors import ORIGINAL
    from w39_waves import frozen

    result = {}
    for source, count in ((COSO, 11775), (WAVES, 7299), (SUPPORT, 1104)):
        folder = week / "jobs/Q37" / source
        if source == COSO:
            require_pin(folder / "done.json", ORIGINAL)
        widths = {"x": 384, "ten": 10, "tags": 19}
        rows, data = frozen(week, source, widths, check)
        if len(rows) != count or len({r["id"] for r in rows}) != count:
            raise ValueError("Q37 source census differs: " + source)
        if any(data[k].shape != (count, n) for k, n in widths.items()):
            raise ValueError("Q37 retained columns differ: " + source)
        result[source] = {
            "rows": count,
            "widths": widths,
            "sourceReceiptPin": lane.pin(folder / "done.json"),
        }
        if source == COSO:
            _, extra = frozen(
                week,
                source,
                ("needX",),
                check,
                job="Q37-coso-vectors",
                original_pin=ORIGINAL,
            )
            if extra["needX"].shape != (count, 384):
                raise ValueError("Supplemental CoSoWELL tag encoder differs")
            result[source]["tagEncoderReceiptPin"] = lane.pin(
                week / "jobs/Q37-coso-vectors" / source / "done.json"
            )
    from w39_rosters import Q30_PIN

    q66 = week / "jobs/Q66"
    prior = lane.read(q66 / "done.json")
    proof = prior["sources"]["recalled-stories"]
    if proof["sourceReceiptPin"] != Q30_PIN or proof["rows"] != 2779:
        raise ValueError("Q66 whole-story receipt changed")
    seen = set()
    for file, digest in sorted(proof["batches"].items()):
        check()
        path = q66 / "stories/batches" / file
        require_pin(path, digest)
        with np.load(path, allow_pickle=False) as d:
            ids = d["id"].tolist()
            if len(set(ids)) != len(ids) or seen.intersection(ids):
                raise ValueError("Repeated Q66 story")
            seen.update(ids)
            for key, width in (("x", 384), ("ten", 10), ("tags", 19)):
                if d[key].shape != (len(ids), width) or not np.isfinite(d[key]).all():
                    raise ValueError("Q66 saved column differs: " + key)
    if len(seen) != 2779:
        raise ValueError("Incomplete Q66 whole-story archive")
    result["recalled-stories"] = {
        "rows": len(seen),
        "sourceReceiptPin": lane.pin(q66 / "done.json"),
    }
    return {
        "sources": result,
        "rows": sum(item["rows"] for item in result.values()),
        "newlyEncoded": 0,
        "priorEventBinding": prior["sources"]["recalled-events"],
        "scope": "Verified retained arrays for the listed four sources. Event heads are distributed across the two hosts.",
    }


def appraisal_inputs(week, job, check):
    if job=="Q93":
        from w39_week42_r45_q93 import q93
        return q93(week,check)
    if job in ("G50", "G56", "G54"):
        source = WAVES if job == "G54" else COSO
        data = (copied if os.name == "nt" else staged)(week, source)
        kinds = {
            "G50": {"past", "yesterday", "future"},
            "G56": {"cookie"},
            "G54": {"long", "short"},
        }[job]
        rows = [r for r in data if r["kind"] in kinds]
        expected = {"G50": 8832, "G56": 2943, "G54": 6693}[job]
    elif job == "G51":
        rows, expected = filler_rows(week, "turns", check), 11919
    elif job == "G55":
        rows, _ = documents(week)
        expected = 24850
    else:
        from w39_week42_rosters import job_rows

        rows, expected = job_rows(week, job, check)
    if len(rows) != expected:
        raise ValueError("Appraisal roster census differs for " + job)
    return rows


def run(week, out, job, guard):
    from w39_week42_topup import READER_JOBS
    from w39_week42_r44 import READER_JOBS as current

    if job in current and job != "Q93":
        from w39_week42_r44_gpu import run as current_reader

        return current_reader(week, out, job, guard)

    if job in READER_JOBS:
        from w39_week42_topup_gpu import run as topup_reader

        return topup_reader(week, out, job, guard)
    if job in ("Q84", "G59"):
        from w39_week42_battles import expansion

        return expansion(week, out, job, guard)
    if job == "Q86":
        return inventory(week, guard.check)
    pilot = job in ("Q78", "G48")
    refs = {}
    if pilot:
        folder, proof, battles = pilot_inputs(week)
        rows = [
            {"id": r["id"] + "-" + k, "text": r[k]} for r in battles for k in ("a", "b")
        ]
        refs = {
            "blindedSourcePin": lane.pin(folder / "source.json"),
            "sourceOrderPin": proof["orderPin"],
        }
    else:
        rows = appraisal_inputs(week, job, guard.check)
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Repeated reader row: " + job)
    name = "r42_battle" if pilot else "features"
    role = "B" if job.startswith("Q") else "W"
    key = role + "-" + name
    proof = {
        "rows": len(rows),
        "orderPin": hash_ids(r["id"] for r in rows),
        "textPin": hash_ids(
            hashlib.sha256(r["text"].encode()).hexdigest() for r in rows
        ),
        **refs,
    }
    carry = job == "Q85" and (out / "B-features/rows.jsonl").exists()
    if carry:
        out = out / "hs"
        out.mkdir(exist_ok=True)
    path = out / "input-binding.json"
    if path.exists() and lane.read(path) != proof:
        raise ValueError("Reader input binding differs")
    lane.write(path, proof)
    result = arm(week, out / key, rows, role, name, guard, q85_hs=carry)
    if carry:
        refs.update(armRoot="hs", carry=lane.read(out / key / "carry.json"))
    return dict(
        aggregate(out, rows, {key: result}), sourceBinding=lane.pin(path), **refs
    )
