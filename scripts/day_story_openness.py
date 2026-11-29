"""Recover only missing tag vectors on one Spark CPU and run the TP76 author comparison."""

import csv
import hashlib
import hmac
import os
import sys
import time

import day_story_order as source
import numpy as np
from day_open_stats import statistics

JOB = "TP76-openness"
WEEK = "22e90646c03230dd8c00fe1cb98ff38149adc445467fd11c8050916ca8fcfbb9"
RAW = "/home/agent/.local/share/sounding-line-archive/20261128-q30-q33/hcV3-stories-recalled.csv"


def encoder(folder):
    import torch
    from transformers import AutoModel, AutoTokenizer

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    settings = {"local_files_only": True, "trust_remote_code": False}
    tok = AutoTokenizer.from_pretrained(folder, **settings)
    model = (
        AutoModel.from_pretrained(
            folder, dtype=torch.float32, attn_implementation="eager", **settings
        )
        .to("cpu")
        .eval()
    )

    def encode(text, check):
        values = []
        with torch.inference_mode():
            for i in range(0, len(text), 32):
                check()
                inp = tok(
                    text[i : i + 32],
                    max_length=128,
                    padding=True,
                    truncation=True,
                    return_tensors="pt",
                )
                values.append(
                    source.lane.core.pooled(
                        model(**inp).last_hidden_state, inp.attention_mask, torch
                    ).numpy()
                )
        return np.concatenate(values)

    return encode


def roster(path, salt, stories):
    from tp31_teacher import sentences

    def key(k, v):
        return hmac.new(salt, (k + "\0" + v).encode(), hashlib.sha256).hexdigest()

    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row, saved in zip(csv.DictReader(stream), stories, strict=True):
            if row["memType"] != "recalled":
                raise ValueError("Unexpected memory category")
            sid = key("story", row["AssignmentId"])
            pieces = sentences(row["story"])
            if (
                sid != saved["id"]
                or key("writer", row["WorkerId"]) != saved["writer"]
                or float(row["openness"]) != saved["openness"]
                or len(pieces) != saved["n"]
            ):
                raise ValueError(
                    "Writer, self-rating or original sentence roster differs"
                )
            for j, text in enumerate(pieces):
                yield hashlib.sha256(f"{sid}:{j}".encode()).hexdigest(), text


def writer_panel(people, sizes, rating, totals):
    writers, code = np.unique(people, return_inverse=True)
    eligible = np.ones(len(writers), dtype=bool)
    y = np.empty(len(writers))
    for j in range(len(writers)):
        s = np.unique(rating[code == j])
        eligible[j] = len(s) == 1 and np.all(np.isfinite(s))
        y[j] = s[0]
    arrays = []
    for total in totals:
        mean = np.zeros((len(writers), total.shape[1]))
        np.add.at(mean, code, total / sizes[:, None])
        arrays.append((mean / np.bincount(code)[:, None])[eligible])
    return y[eligible], arrays, int((~eligible).sum())


def run(check):
    from itertools import islice
    from pathlib import Path

    day, lane, bound = source.host.DAY, source.lane, source.host.bound
    area = day / (JOB + "-a")
    root = day / "archive-b/jobs/Q30"
    cfg = lane.read(bound(day / "archive-b/spark.json", source.REG))
    rec = lane.read(bound(root / "receipt.json", source.SOURCE))
    if (
        rec["result"]["sourcePin"] != source.ARCHIVE
        or rec["result"]["frozen"]["encoderManifestsIdentical"]
        or cfg["weekRegistration"] != WEEK
        or lane.read(root / "complete.json") != {"sourceReceiptPin": source.SOURCE}
    ):
        raise ValueError("Wrong Q30 receipt, encoder or archive qualification")
    release = lane.read(root / "released.json")
    if (
        release["owner"] != rec["owner"]
        or release["exitCode"]
        or not all(
            release[k] for k in ("nativeExited", "childWaited", "sharedLeaseReacquired")
        )
    ):
        raise ValueError("Q30 release differs")
    week = day.parent / "week-20261122"
    pins = lane.read(bound(week / "registration.json", WEEK))["models"]
    models = week / "models"

    def guarded():
        check()
        if any((day / p / "STOP").exists() for p in ("archive", "archive-b")):
            raise RuntimeError("Archive STOP")

    for name, h in pins.items():
        if name.startswith("need/") or name in ("tags.npz", "channels.npz"):
            guarded()
            bound(models / name, h)
    if not any(n.startswith("need/") for n in pins):
        raise ValueError("Missing tag encoder pins")
    with np.load(models / "tags.npz", allow_pickle=False) as f:
        need, bias = (
            f["weights"][5],
            f["bias"][5],
        )  # curiosity in the registered tag order
    with np.load(models / "channels.npz", allow_pickle=False) as f:
        [column] = np.flatnonzero(f["active"] == 0)
        params = f["parameters"][:, column]
        seek, intercept = params[:-1], params[-1]
    stories = lane.read(bound(root / "stories.json", rec["artifacts"]["stories.json"]))
    sizes = np.array([s["n"] for s in stories])
    parent = np.repeat(np.arange(len(sizes)), sizes)
    people = [s["writer"] for s in stories]
    if (len(sizes), len(parent), len(set(people))) != (2779, 49395, 2662):
        raise ValueError("Original cohort differs")
    salt = (root.parent.parent / "Q30-private-salt").read_bytes()
    if len(salt) != 32:
        raise ValueError("Q30 salt differs")
    chunks = area / "need-blocks"
    chunks.mkdir()
    raw = bound(Path(RAW), source.ARCHIVE)
    items = roster(raw, salt, stories)
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    encode = encoder(models / "need")
    totals = [np.zeros((len(sizes), n)) for n in (2, 384, 384)]
    gaps, started = {}, time.monotonic()
    progress = area / "progress.json"
    hash_list = hashlib.sha256()
    for i in range(0, len(parent), 100):
        guarded()
        keys, texts = zip(*islice(items, 100), strict=True)
        fname = f"from-{i:06d}.npz"
        orig = "frozen/" + fname
        with np.load(
            bound(root / orig, rec["artifacts"][orig]), allow_pickle=False
        ) as f:
            if list(keys) != f["id"].tolist():
                raise ValueError("Recovered sentence keys differ")
            base = f["x"].astype(float)
            probs = np.column_stack((f["tags"][:, 5], f["ten"][:, 0]))
        if np.any((probs <= 0) | (probs >= 1)) or not np.isfinite(probs).all():
            raise ValueError("A saved trained score has no finite logit")
        x = encode(texts, guarded)
        if (
            x.shape != base.shape
            or x.shape != (len(keys), 384)
            or not np.isfinite(x).all()
        ):
            raise ValueError("Frozen vectors differ in dimension or finiteness")
        if i == 0:
            expected = np.column_stack(
                (x.astype(float) @ need + bias, base @ seek + intercept)
            )
            error = np.max(np.abs(1 / (1 + np.exp(-expected)) - probs), axis=0)
            if error.max() > 1e-5:
                raise ValueError(
                    f"First-100 probability differences {error.tolist()} exceed CU tolerance"
                )
            gaps = dict(zip(("curiosity", "SEEKING"), error.tolist(), strict=True))
            lane.write(
                area / "pilot.json",
                {
                    "rows": len(keys),
                    "seconds": time.monotonic() - started,
                    "probabilityGaps": gaps,
                },
            )
        tmp = chunks / (fname + ".partial")
        with tmp.open("xb") as stream:
            np.savez_compressed(
                stream, x=x, order=hashlib.sha256("".join(keys).encode()).hexdigest()
            )
        dst = chunks / fname
        tmp.rename(dst)
        hash_list.update(fname.encode() + bytes.fromhex(lane.pin(dst)))
        ix = parent[i : i + len(keys)]
        for total, vec in zip(
            totals, (np.log(probs) - np.log1p(-probs), x, base), strict=True
        ):
            np.add.at(total, ix, vec)
        lane.write(
            progress,
            {
                "at": lane.now(),
                "rows": i + len(keys),
                "total": len(parent),
                "seconds": time.monotonic() - started,
            },
        )
    if next(items, None) is not None:
        raise ValueError("Extra source sentence")
    y, (trained, need_x, base_x), excluded = writer_panel(
        people, sizes, np.array([s["openness"] for s in stories]), totals
    )
    census = {
        "stories": len(sizes),
        "sentences": len(parent),
        "writers": len(set(people)),
        "eligible": len(y),
        "conflictingOrInvalidRatings": excluded,
        "probabilityGaps": gaps,
        "privateVectorFiles": len(range(0, len(parent), 100)),
        "privateManifest": hash_list.hexdigest(),
    }
    lane.write(area / "census.json", census)
    a, b = statistics(y, trained, (need_x, base_x), (need, seek), guarded)
    for k, v in zip("ab", (a, b), strict=True):
        lane.write(area / f"build-{k}.json", v)
    return {
        "Q30": source.SOURCE,
        "files": {
            name: lane.pin(area / name)
            for name in (
                "census.json",
                "build-a.json",
                "build-b.json",
                "pilot.json",
                "progress.json",
            )
        },
    }


if __name__ == "__main__":
    sys.exit(source.main(JOB, run, __file__))
