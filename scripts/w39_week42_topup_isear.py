"""TP175. Keep the original ISEAR readings and supplement their missing vector basis."""

import importlib.util
import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_content import CHANNEL, PRIDE, Q21
from rapid_gpu import require_pin
from rapid_head_check import HEAD
from rapid_nulls import heads
from scipy.special import expit
from w39_week42_blocks import STEPS, averages, writer_halves
from w39_week42_topup import BUNDLE_PIN
from w39_week42_topup_cal import event_gate

NAMES = ["PLEA", "EXPC", "INTS", "CAUS-self", "CAUS-another"]
SENSITIVITY = "TP175-three-ratings"
REGISTRATION = Path(__file__).with_name("w39_week42_isear_sensitivity_registration.json")
UNITS = ("TP175-event", "TP175-halves", "TP175-respondent", SENSITIVITY)
ISEAR_TEXT = "98e1db40cf3f2a08e649ab41a94c617ad66e780c8e74f9b6ff59050cbdc45055"
BASE_INTAKE = "e1d74ca91f391fa702a0aa8c395761c260a3fccd928c2855e5cc20c35f8e22b1"
PACK = "3195a406e777a664845b18e3d647b38f09f232430e0509330ffc2cd2ac49bccf"


def targets(codes):
    """Retain original ordinal steps and distinguish a missing cause from a negative answer."""
    ratings = np.asarray(codes, dtype=int)
    if ratings.ndim != 2 or ratings.shape[1] != 4 or np.any(ratings < 0) or np.any(ratings > [3, 3, 4, 4]):
        raise ValueError("Unexpected ISEAR response code")
    values = ratings[:, :3].astype(float)
    values[values == 0] = np.nan
    causes = ratings[:, 3]
    indicators = np.column_stack((causes == 1, np.isin(causes, [2, 3]))).astype(float)
    indicators[causes == 0] = np.nan
    return np.column_stack((values, indicators))


def checked_vectors(path, rows, historical, weights, bias, binding, encoder):
    """An atomic batch can resume only against the same input, encoder and saved tag scores."""
    ids = np.asarray([r["id"] for r in rows])
    if path.is_file():
        with np.load(path, allow_pickle=False) as saved:
            if str(saved["binding"]) != binding or not np.array_equal(saved["ids"], ids):
                raise ValueError("Saved ISEAR vector batch has different inputs")
            vectors = saved["vectors"]
    else:
        vectors = np.asarray(encoder([r["text"] for r in rows]))
    if vectors.shape != (len(ids), weights.shape[1]) or historical.shape != (len(ids), len(weights)):
        raise ValueError("ISEAR tag or encoder dimensions changed")
    gap = float(np.max(np.abs(expit(vectors @ weights.T + bias) - historical)))
    if not np.isfinite(gap) or gap > 1e-5:
        raise ValueError("Encoder does not reproduce the saved ISEAR tag scores")
    if not path.exists():
        partial = path.with_suffix(".partial")
        with partial.open("wb") as file:
            np.savez(file, ids=ids, vectors=vectors, binding=binding)
            file.flush()
            os.fsync(file.fileno())
        partial.replace(path)
    return vectors, gap


def original_heads(week):
    from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS

    loc = week.parent
    need = loc / "nine-channel/c0-b/rp-need-1"
    base = loc / "readers/models/minilm"
    require_pin(base / "intake.json", BASE_INTAKE)
    require_pin(need / "pack.json", PACK)
    info = lane.read(need / "pack.json")
    cb = lane.read(loc / "person-teacher/cb/frozen-b/binding.json")
    if (cb["needPack"] != "rp-need-1@" + PACK or cb["channelHead"] != CHANNEL
            or info["head"]["sha256"] != HEAD or info["token_cap"] != 128):
        raise ValueError("Wrong original need head or token limit")
    # The original base and need copies bind identical inference files on this cohort.
    # Check the two manifests before reusing a single, CPU-only embedding.
    base_files = lane.read(base / "intake.json")["files"]
    need_files = {k.removeprefix("encoder/"): v for k, v in info["encoder"]["files"].items()
                  if not k.startswith("encoder/.cache/") and k != "encoder/intake.json"}
    if base_files != need_files:
        raise ValueError("The two registered ISEAR encoders differ")
    for key, digest in base_files.items():
        require_pin(base / key, digest)
    model = loc / "week-20261122/TP58-candidate-b/payload/models"
    require_pin(model / "tags.npz", HEAD)
    require_pin(model / "pride.npz", PRIDE)
    transfer = lane.read(loc / "week-20261122/Q21-transfer.json")
    original = week.parents[1] / transfer["mirror"] / "receipt.json"
    require_pin(original, Q21)
    if not (transfer["nativeExited"] and transfer["priorFlockReleased"] and lane.read(original)["outputs"]["pride.npz"] == PRIDE):
        raise ValueError("Missing PRIDE source binding")
    mapped = [j for j, tag in enumerate(TAGS) if tag in TAG_MAP_V2]
    with np.load(model / "tags.npz", allow_pickle=False) as head, np.load(model / "pride.npz", allow_pickle=False) as pride:
        weights, bias, theta = head["weights"], head["bias"], pride["theta"].reshape(-1)
    if len(mapped) != 17 or weights.shape != (19, 384) or theta.shape != (385,):
        raise ValueError("Wrong ISEAR head basis")
    return base, mapped, weights, bias, theta


def inputs(week, binding, check):
    from w39_week42_topup_bindings import isear_rows

    root = week.parent / "person-teacher/cb"
    roster = root / "isear.json"
    require_pin(roster, ISEAR_TEXT)
    meta = root / "isear-meta.json"
    require_pin(meta, binding["sourcePin"])
    rows = lane.read(roster)
    meta_rows = isear_rows(meta)
    if (len(rows) != 7666 or any(set(row) != {"id", "text"} for row in rows)
            or [r["id"] for r in rows] != [r[0] for r in meta_rows]):
        raise ValueError("Text, metadata and original ISEAR order differ")
    people, group = np.unique([r[1] for r in meta_rows], return_inverse=True)
    feelings, feeling = np.unique([r[2] for r in meta_rows], return_inverse=True)
    if len(people) != 1096 or len(feelings) != 7 or len(set(zip(group, feeling))) != len(rows):
        raise ValueError("ISEAR person/feeling grid differs")
    y = targets([r[3:] for r in meta_rows])
    model, mapped, weights, bias, theta = original_heads(week)
    cache = week / "cards/TP175-event/vectors"
    cache.mkdir(parents=True, exist_ok=True)
    encoder = None
    def encode(texts):
        nonlocal encoder
        if encoder is None:
            import torch
            torch.set_num_threads(1)
            torch.set_num_interop_threads(1)
            from sentence_transformers import SentenceTransformer
            encoder = SentenceTransformer(str(model), device="cpu", local_files_only=True, trust_remote_code=False)
            encoder.max_seq_length = 128
        return encoder.encode(texts, batch_size=16, normalize_embeddings=True, show_progress_bar=False)

    all_x, all_scores, pins = [], [], {}
    max_gap = 0.
    for start in range(0, len(rows), 128):
        check()
        part = rows[start:start + 128]
        filename = f"{start:07d}.npz"
        old = root / "frozen-b/isear" / filename
        previous = binding["frozenBatchPins"][filename]
        require_pin(old, previous)
        with np.load(old, allow_pickle=False) as f:
            scores = f["values"]
            if not np.array_equal(f["ids"], [r["id"] for r in part]) or scores.shape != (len(part), 28):
                raise ValueError("ISEAR frozen readings have a different roster")
        stamp = lane.string_pin(f"{ISEAR_TEXT}|{BASE_INTAKE}|{HEAD}|{previous}|cap128/normalized")
        path = cache / filename
        x, gap = checked_vectors(path, part, scores[:, :19], weights, bias, stamp, encode)
        max_gap = max(gap, max_gap)
        pins[filename] = lane.pin(path)
        all_x.append(x)
        all_scores.append(scores)
    x, scores = np.vstack(all_x), np.vstack(all_scores)
    channel = np.column_stack((scores[:, 19:], expit(x.astype(float) @ theta[:-1] + theta[-1])))
    if not np.isfinite(channel).all():
        raise ValueError("Nonfinite channel supplement")
    blocks = {"feeling": np.eye(7)[feeling], "channel": channel, "need": scores[:, mapped]}
    return y, blocks, people, group, x, weights[mapped], bias[mapped], pins, max_gap


def three_ratings(y, people, who, spec):
    if spec["unit"] != SENSITIVITY or spec["targets"] != NAMES[:3] or y.shape[1] != 5:
        raise ValueError("Unexpected ISEAR sensitivity targets")
    half = writer_halves(people)[who]
    return y[:, :3], {"all": slice(None), "0": half == 0, "1": half == 1}


def fit(week, name, check):
    if name not in UNITS:
        raise ValueError("Unknown ISEAR unit")
    root = week / "cards"
    calfile = root / "TP175-cal/result.json"
    cal = lane.read(calfile)
    bind = root / "TP175-bind/result.json"
    qual = root / "TP182-qualify-workstation/result.json"
    require_pin(bind, cal["pins"]["binding"])
    require_pin(qual, cal["pins"]["qualification"])
    require_pin(calfile.parent / "pf_events.tsv", cal["tablePin"])
    if cal["state"] != "complete" or cal["bundlePin"] != BUNDLE_PIN or not event_gate(cal["table"])["passed"]:
        raise ValueError("ISEAR calibration gate did not pass")
    proof = lane.read(qual)["selftests"]["operators"]["blocks"]
    operator = week / "bundle43/ops/op_blocks.py"
    require_pin(operator, proof["sha256"])
    if not proof["passed"]:
        raise ValueError("ISEAR block operator selftest failed")
    mod = importlib.util.spec_from_file_location("topup_blocks", operator)
    op = importlib.util.module_from_spec(mod)
    mod.loader.exec_module(op)
    parent = lane.read(root / "TP175-event/result.json") if name != "TP175-event" else None
    if parent is not None and parent["pins"]["calibration"] != lane.pin(calfile):
        raise ValueError("Empirical parent used a different ISEAR calibration")
    y, blocks, people, who, x, weights, bias, batches, gap = inputs(week, lane.read(bind), check)
    by_person = name == "TP175-respondent"
    event_halves = writer_halves(people)[who] if name == "TP175-halves" else None
    if by_person:
        y = averages(y, who)
        blocks = {k: averages(v, who) for k, v in blocks.items()}
    rotations = np.empty((200, *blocks["need"].shape), dtype=float)
    for i in range(len(rotations)):
        check()
        rotated = expit(x @ heads(weights, "TP161", "rot", i).T + bias)
        rotations[i] = averages(rotated, who) if by_person else rotated
    group = np.arange(len(people)) if by_person else who
    splits = {"all": slice(None)} if event_halves is None else {str(i): event_halves == i for i in range(2)}
    pins = {"binding": lane.pin(bind), "calibration": lane.pin(calfile), "operator": lane.pin(operator),
            "reports": ISEAR_TEXT, "encoder": BASE_INTAKE, "tagHead": HEAD, "PRIDE": PRIDE, "Q21": Q21,
            "batchManifest": lane.string_pin("|".join(batches.values()))}
    if parent is not None and pins != parent["pins"]:
        raise ValueError("ISEAR follow-up has different parent inputs")
    ratings = NAMES
    role = "descriptive" if by_person else "registered"
    if name == SENSITIVITY:
        spec = lane.read(REGISTRATION)
        prior = {}
        for key in ("TP175-event", "TP175-halves"):
            path = root / key / "result.json"
            require_pin(path, spec["parents"][key])
            prior.update(lane.read(path)["fits"])
        pins.update(registration=lane.pin(REGISTRATION), **spec["parents"])
        y, splits = three_ratings(y, people, who, spec)
        ratings, role = spec["targets"], "exploratory"
    reports = {}
    for label, mask in splits.items():
        check()
        dest = root / name / (label + "-fit.json")
        if dest.exists():
            saved = lane.read(dest)
            if saved["pins"] != pins or saved["unit"] != name or saved["split"] != label:
                raise ValueError("Saved ISEAR fit used other inputs")
            result = saved["result"]
        else:
            result = op.run(y[mask], {k: v[mask] for k, v in blocks.items()}, group[mask], ["feeling"],
                            STEPS if by_person else STEPS[:1], rot={"need": rotations[:, mask]},
                            n_folds=5, ridge=1., B=2000, n_shuffle=200, seed=0, score_names=ratings)
            lane.write(dest, {"unit": name, "split": label, "pins": pins, "result": result})
        if name == SENSITIVITY:
            scores = result["steps"]["need_after_all"]["scores"]
            original = prior[label]["result"]["steps"]["need_after_all"]["scores"]
            for rating in ratings:
                for field in ("n", "have_skill", "full_skill", "gain"):
                    if not np.isclose(scores[rating][field], original[rating][field], rtol=0, atol=1e-10):
                        raise ValueError("ISEAR sensitivity changed a saved individual score")
            verdict = {"verdict": "exploratory", "reason": "No calibrated three-score margin."}
        else:
            verdict = op.verdict(result, "adds", m=.01, step="need_after_all", group="all")
        reports[label] = {"people": len(np.unique(group[mask])), "rows": len(group[mask]), "result": result,
                          "verdict": verdict}
    return {"unit": name, "fits": reports, "pins": pins, "maxOriginalTagDifference": gap,
            "people": len(people), "reports": len(who), "role": role,
            "respondentsWithIncompleteFeelingGrid": int(np.sum(np.bincount(who) != 7))}


def measure(week, name, check):
    from w39_cpu import guarded_child
    dest = week / "cards" / name / "operator-result.json"
    if not dest.is_file():
        env = dict(os.environ, CUDA_VISIBLE_DEVICES="", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                   OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", TOKENIZERS_PARALLELISM="false")
        if guarded_child([sys.executable, "-B", str(Path(__file__).resolve()), str(week), name], check, env=env):
            raise RuntimeError("ISEAR worker exited before completing its fit")
    result = lane.read(dest)
    if result["unit"] != name or result["pins"]["calibration"] != lane.pin(week / "cards/TP175-cal/result.json"):
        raise ValueError("Stale ISEAR operator result")
    return result


if __name__ == "__main__":
    from w39_lock import check
    week, name = Path(sys.argv[1]), sys.argv[2]
    lane.write(week / "cards" / name / "operator-result.json",
               fit(week, name, lambda: check(week, Path(os.environ["W39_BLOCK_DIR"]))))
