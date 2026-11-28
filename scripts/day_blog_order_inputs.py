"""Bind Q31's recovered loss decisions to the registered Q20 window order. No text is needed."""

import json
import zipfile
from pathlib import Path

import numpy as np
from day_q31_recovery import REG
from rapid_cpu_dispatch import ROOT, confirmed
from rapid_head_check import Q20, bound, read
from rapid_head_roster import INPUT
from rapid_marks import template
from rapid_q31_agreement import batches
from rapid_word_contrasts import draws
from tompathy_engine.eval.readers.tp30 import CHANNELS
from week_people import WEEK, rows
from word_table_lane import pin

RECOVERED = "ac36cc560ab50245c49a3d06962fc27f1a4eece14695747d21f71f8ffebe5c0a"


def prepare(out, check):
    recovery = ROOT.parent / "day-20261128/Q31-recovery"
    verified = read(recovery / "local-verification.json")
    d = read(bound(recovery / "derived.json", RECOVERED))
    if (
        verified["sourcePin"] != RECOVERED
        or verified["archivePin"] != d["archiveSha256"]
        or d["sourceRegistration"] != REG
        or d["originalExit"] != 1
        or d["newInference"]
        or not d["release"]["sharedLeaseReacquired"]
        or not d["release"]["childWaited"]
        or d["release"]["owner"] != d["owner"]
    ):
        raise ValueError("Missing verified original released Q31 failure")
    cfg = read(bound(ROOT / "Q31-registration.json", REG))
    src = ROOT / "Q31-inputs-a"
    if confirmed(src) != cfg["selectionReceiptPin"]:
        raise ValueError("Original loss selection differs")
    meta = read(src / "receipt.json")["result"]
    selected = read(bound(src / "selection.json", cfg["selectionPin"]))["loss"]
    join_rows = read(bound(src / "local-joins.json", meta["joinPin"]))["loss"]
    posts = {post: (key, win) for key, post, win in join_rows}
    if (
        len(posts) != len(selected)
        or len(selected) != 1054
        or [r[0] for r in selected] != [r[0] for r in join_rows]
        or any(len(win) < 6 for _, _, win in join_rows)
    ):
        raise ValueError("Selected posts or registered window roster differs")
    valid = []
    parse = template("loss")[2]
    with zipfile.ZipFile(
        bound(recovery / "original.zip", verified["archivePin"])
    ) as archive:
        classified = batches(
            None, "loss", len(selected), cfg, "B", 1, check, d["artifacts"], archive
        )
        for r, (key, _) in zip(classified, selected, strict=True):
            if (
                key != r["id"]
                or parse(json.loads(r["response"])) != r["values"]
                or r["values"] is None
            ):
                raise ValueError("Recovered valid loss response differs")
            valid.append(r["values"]["loss"])
    authors = {}
    prior = WEEK / "Q20-inputs-a"
    intake = read(bound(prior / "receipt.json", INPUT))
    for i, row in enumerate(
        rows(bound(prior / "local-joins.jsonl.gz", intake["joinsPin"]))
    ):
        if i % 4096 == 0:
            check()
        p = row["id"]
        if p in posts:
            if p in authors or not row["qualifies"] or row["windows"] != posts[p][1]:
                raise ValueError("Window order or post membership differs")
            authors[p] = row["author"]
    if len(authors) != len(posts):
        raise ValueError("Missing writer or post")
    transfer = read(WEEK / "Q20-transfer.json")
    mirror = Path(transfer["mirror"])
    original = read(bound(mirror / "receipt.json", Q20))
    if (
        not transfer["nativeExited"]
        or not transfer["priorFlockReleased"]
        or transfer["sourceReceiptPin"] != Q20
    ):
        raise ValueError("Missing Q20 return")
    wanted = {w for _, _, ws in join_rows for w in ws}
    values = {}
    columns = [CHANNELS.index(k) for k in ("SEEKING", "RAGE", "FEAR", "PANIC/GRIEF")]
    fragments = out / "selected-shards"
    fragments.mkdir()
    journal = out / "intake-progress.jsonl"
    journal.touch(exist_ok=False)
    for name, h in original["outputs"].items():
        if not name.startswith("scores-"):
            continue
        check()
        with np.load(bound(mirror / name, h), allow_pickle=False) as f:
            ids = f["ids"].astype(str)
            take = [i for i, k in enumerate(ids) if k in wanted]
            if take:
                scores = f["channels"][take][:, columns]
                part = fragments / Path(name).name
                with part.open("xb") as dest:
                    np.savez_compressed(dest, ids=ids[take], channels=scores)
                entry = {
                    "shard": name,
                    "source": h,
                    "selected": pin(part),
                    "rows": len(take),
                }
                for k, x in zip(ids[take], scores, strict=True):
                    if k in values or not np.isfinite(x).all():
                        raise ValueError(
                            "Duplicate or nonfinite selected window forecast"
                        )
                    values[k] = x
            else:
                entry = {"shard": name, "source": h, "rows": 0}
            with journal.open("a", encoding="utf8", newline="\n") as log:
                log.write(json.dumps(entry) + "\n")
    if set(values) != wanted:
        raise ValueError("Not every enrolled window has its original forecast")
    windows = np.stack([values[k] for _, _, group in join_rows for k in group])
    people, who = np.unique([authors[p] for _, p, _ in join_rows], return_inverse=True)
    f = out / "blog-raw.npz"
    with f.open("xb") as dest:
        np.savez_compressed(
            dest,
            length=np.array([len(group) for _, _, group in join_rows]),
            loss=np.asarray(valid, bool),
            who=who,
            sentence=windows,
            weights=draws(len(people)).astype(np.uint16),
        )
    return {
        "Q31Derived": RECOVERED,
        "Q31Registration": REG,
        "Q31Selection": cfg["selectionReceiptPin"],
        "Q20Forecasts": Q20,
        "panels": {
            "blog": {
                "pin": pin(f),
                "texts": len(posts),
                "writers": len(people),
                "lossTexts": sum(valid),
                "windows": len(windows),
                "uniqueWindows": len(values),
            }
        },
        "scope": "Reader B classified loss from the opening; G13's W panel has no loss judgments. File the conditional window contrasts without independent loss-mark qualification.",
    }
