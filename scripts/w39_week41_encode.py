"""Source-bound frozen vectors for the four Round 41 encoder passes."""

import gzip
import hashlib
import json
from itertools import islice

import numpy as np
import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from scipy.special import expit
from w39_frozen import Q21, REG
from w39_leg40_gpu import pride
from w39_leg40_sources import STAGE
from w39_leg40_vectors import save_batch, tag_encoder


def read_inputs(week, job):
    if job == "Q64":
        folder = STAGE / "winning-args-corpus"
        record = lane.read(folder / "STAGED.json")
        intake = lane.read(week / "cards/TP127-intake/result.json")
        require_pin(folder / "STAGED.json", intake["markerPin"])
        path = folder / "utterances.jsonl"
        pin = next(r["sha256"] for r in record["files"] if r["path"] == path.name)
        require_pin(path, pin)
        with path.open(encoding="utf8") as f:
            for line in f:
                r = json.loads(line)
                yield {
                    "id": hashlib.sha256(
                        ("Q64:41:" + str(r["id"])).encode()
                    ).hexdigest(),
                    "text": r["text"],
                }
        return
    folder = week / "week41/inputs"
    manifest = lane.read(folder / (job + ".json"))
    path = folder / (job + ".jsonl.gz")
    require_pin(path, manifest["pin"])
    with gzip.open(path, "rt", encoding="utf8") as f:
        for line in f:
            row = json.loads(line)
            if set(row) != {"id", "text"}:
                raise ValueError("Unexpected encoder input fields")
            yield row


def batches(week, folder, rows, expected, guard, *, heads=False, taught=False):
    folder.mkdir(parents=True, exist_ok=True)
    require_pin(fit.ROOT / "registration.json", REG)
    for name, h in lane.read(fit.ROOT / "registration.json")["models"].items():
        if name.startswith("base/"):
            guard.check()
            require_pin(fit.MODELS / name, h)
    base = fit.encoder("base", 128)
    if heads:
        theta = pride()
        tag, tw, tb = tag_encoder(guard)
    if taught:
        path = week / "cards/TP121/competence-direction.npz"
        require_pin(path, lane.read(path.parent / "result.json")["directionPin"])
        with np.load(path, allow_pickle=False) as f:
            mu, sd, direction = (f[k] for k in ("mu", "sd", "direction"))
    seen, files = set(), {}
    count = scored = reused = 0
    missing = {"null": 0, "blank": 0, "deleted": 0}
    stream = iter(rows)
    while group := list(islice(stream, 256)):
        guard.check()
        all_ids = [r["id"] for r in group]
        all_texts = [r["text"] for r in group]
        if len(set(all_ids)) != len(all_ids) or seen.intersection(all_ids):
            raise ValueError("Repeated encoder source key")
        seen.update(all_ids)
        keep = []
        for j, t in enumerate(all_texts):
            reason = None
            if t is None:
                reason = "null"
            elif not isinstance(t, str):
                raise ValueError("Unexpected encoder input type")
            elif not t.strip():
                reason = "blank"
            elif taught and t.strip().lower() in ("[deleted]", "[removed]"):
                reason = "deleted"
            if reason:
                if not taught:
                    raise ValueError(
                        "Missing text in a complete sentence/reason roster"
                    )
                missing[reason] += 1
            else:
                keep.append(j)
        ids = [all_ids[j] for j in keep]
        texts = [all_texts[j] for j in keep]
        path = folder / f"from-{count:07}.npz"
        textpin = hashlib.sha256(
            json.dumps(texts, ensure_ascii=False).encode()
        ).hexdigest()
        original = folder.parent / "batches" / path.name
        if taught and original.is_file():
            with np.load(original, allow_pickle=False) as f:
                if (
                    list(f["id"]) != all_ids
                    or str(f["textPin"])
                    != hashlib.sha256(
                        json.dumps(all_texts, ensure_ascii=False).encode()
                    ).hexdigest()
                ):
                    raise ValueError("Original partial batch source changed")
                if not path.exists():
                    saved = {
                        k: f[k][keep]
                        for k in (
                            "id",
                            "x",
                            "ten",
                            "tags",
                            "needX",
                            "tagLogits",
                            "competence",
                        )
                    }
                    save_batch(path, **saved, textPin=np.array(textpin))
            reused += len(keep)
        if not ids:
            count += len(group)
            continue
        if not path.exists():
            x = base(texts)
            arrays = {"id": np.asarray(ids), "x": x, "textPin": np.array(textpin)}
            if heads:
                need = tag(texts)
                logits = need @ tw.T + tb
                arrays.update(
                    needX=need,
                    tagLogits=logits,
                    tags=expit(logits),
                    ten=np.column_stack(
                        (
                            fit.channels(x),
                            expit(x.astype(float) @ theta[:-1] + theta[-1]),
                        )
                    ),
                )
            if taught:
                arrays["competence"] = ((x.astype(float) - mu) / sd) @ direction
            save_batch(path, **arrays)
        with np.load(path, allow_pickle=False) as f:
            if str(f["textPin"]) != textpin or list(f["id"]) != ids:
                raise ValueError("Stale saved encoder batch")
            shapes = {"x": (len(ids), 384)}
            if heads:
                shapes.update(
                    ten=(len(ids), 10),
                    tags=(len(ids), 19),
                    needX=(len(ids), 384),
                    tagLogits=(len(ids), 19),
                )
            for k, shape in shapes.items():
                if f[k].shape != shape or not np.isfinite(f[k]).all():
                    raise ValueError("Invalid saved encoder output " + k)
            if taught and (
                f["competence"].size != len(ids)
                or not np.isfinite(f["competence"]).all()
            ):
                raise ValueError("Invalid taught direction")
        files[path.name] = lane.pin(path)
        count += len(group)
        scored += len(ids)
        lane.write(
            folder.parent / "progress.json",
            {"rows": count, "valid": scored, "total": expected, "at": lane.now()},
        )
    if count != expected:
        raise ValueError("Encoder roster count differs")
    if taught and (
        missing != {"null": 396, "blank": 10, "deleted": 7678} or scored != 285213
    ):
        raise ValueError("CMV source exclusions differ from the intake audit")
    return {
        "rows": count,
        "valid": scored,
        "excluded": missing,
        "reusedEligibleRows": reused,
        "batchDirectory": folder.name,
        "batches": files,
        "modelRegistration": REG,
    }


def reuse_sources(week, out, guard):
    from w39_rosters import Q30_PIN, stories
    from w39_source import SUPPORT, WAVES

    refs = {}
    for name, count in ((WAVES, 7299), (SUPPORT, 1104)):
        old = week / "jobs/Q37" / name
        receipt = lane.read(old / "done.json")
        seen = set()
        for file, h in receipt["batches"].items():
            guard.check()
            path = old / "batches" / file
            require_pin(path, h)
            with np.load(path, allow_pickle=False) as data:
                ids = data["id"].tolist()
                if seen.intersection(ids) or len(ids) != len(set(ids)):
                    raise ValueError("Repeated frozen source key")
                seen.update(ids)
                for k, d in (("x", 384), ("tags", 19), ("ten", 10)):
                    if data[k].shape != (len(ids), d) or not np.isfinite(data[k]).all():
                        raise ValueError("Invalid reused " + k)
        if len(seen) != receipt["rows"] or len(seen) != count:
            raise ValueError("Q37 source census differs")
        refs[name] = {
            "rows": count,
            "sourceReceiptPin": lane.pin(old / "done.json"),
            "reused": ["x", "ten", "tags"],
        }
    reg = lane.read(fit.ROOT / "registration.json")
    manifest = fit.ROOT / "Q21-inputs.json"
    require_pin(manifest, reg["manifests"]["Q21"])
    basefile = fit.ROOT / "Q21-inputs/envent-forecast.npz"
    basepin = lane.read(manifest)["files"][basefile.name]
    require_pin(basefile, basepin)
    q = fit.ROOT / "jobs/Q21"
    require_pin(q / "receipt.json", Q21)
    tenpin = lane.read(q / "receipt.json")["outputs"]["envent-ten.npz"]
    require_pin(q / "envent-ten.npz", tenpin)
    with (
        np.load(basefile, allow_pickle=False) as x,
        np.load(q / "envent-ten.npz", allow_pickle=False) as t,
    ):
        if (
            x["x"].shape != (6600, 384)
            or t["ten"].shape != (6600, 10)
            or not np.array_equal(x["nine"], t["ten"][:, :9])
        ):
            raise ValueError("Event source forecasts differ")
    refs["recalled-events"] = {
        "rows": 6600,
        "basePin": basepin,
        "tenPin": tenpin,
        "workstationTagFile": ".local/nine-channel/tp28-a/envent/scores.npz",
        "workstationTagPin": "9c60dccf71a0aea3dde05615c68a78490a2b322e14a8cf391f2dc06b3bf0b56d",
    }
    full, _, _, _ = stories(week)
    result = batches(week, out / "stories/batches", full, 2779, guard, heads=True)
    refs["recalled-stories"] = {
        "rows": 2779,
        "sourceReceiptPin": Q30_PIN,
        "unit": "whole story",
        "batches": result["batches"],
    }
    return {"rows": 7299 + 1104 + 6600 + 2779, "sources": refs, "newlyEncoded": 2779}


def encode(week, out, job, guard):
    if job == "Q66":
        return reuse_sources(week, out, guard)
    expected = (
        293297
        if job == "Q64"
        else lane.read(week / "week41/inputs" / (job + ".json"))["rows"]
    )
    return batches(
        week,
        out / ("eligible-batches" if job == "Q64" else "batches"),
        read_inputs(week, job),
        expected,
        guard,
        heads=job == "Q64",
        taught=job == "Q64",
    )
