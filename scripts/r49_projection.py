"""Conditional TP287 projection phase. Offline only, under the second verified W lease."""

import os
from collections import Counter
from pathlib import Path

import numpy as np
import r49_stage as stage
import r49_student as student
import r49_temporal as temporal
import word_table_lane as lane
from r49_partner import split
from r49_scrub import part
from r49_ticks import materialize

PROTOCOL = "e6ae6542dfdae233e9bbf72db2b6043b3889565c4bf8e89aaea0778d499dce1a"
INTAKE = "e1d74ca91f391fa702a0aa8c395761c260a3fccd928c2855e5cc20c35f8e22b1"
WEIGHT = "53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db"
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"


def verify_encoder(path, check):
    if lane.pin(path / "intake.json") != INTAKE:
        raise ValueError("text encoder intake changed")
    meta = lane.read(path / "intake.json")
    if (
        meta["id"] != "sentence-transformers/all-MiniLM-L6-v2"
        or meta["revision"] != REVISION
        or meta["files"]["model.safetensors"] != WEIGHT
    ):
        raise ValueError("wrong model")
    for name, digest in meta["files"].items():
        check()
        if lane.pin(path / name) != digest:
            raise ValueError("encoder file changed")
    config = lane.read(path / "config.json")
    if (
        config["hidden_size"] != 384
        or config["num_hidden_layers"] != 6
        or config["max_position_embeddings"] != 512
    ):
        raise ValueError("wrong text encoder shape")


def encoder(path, check):
    os.environ["TOKENIZERS_PARALLELISM"] = "false"
    import torch
    from transformers import AutoModel, AutoTokenizer

    if os.environ["CUDA_VISIBLE_DEVICES"] != "-1" or torch.cuda.is_available():
        raise RuntimeError("require offline workstation CPU")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    verify_encoder(path, check)
    tokenizer = AutoTokenizer.from_pretrained(
        path, local_files_only=True, trust_remote_code=False
    )
    model, info = AutoModel.from_pretrained(
        path,
        local_files_only=True,
        trust_remote_code=False,
        use_safetensors=True,
        attn_implementation="eager",
        output_loading_info=True,
    )
    if any(
        info.get(k)
        for k in ("missing_keys", "unexpected_keys", "mismatched_keys", "error_msgs")
    ):
        raise ValueError("text encoder state mismatch")
    model.cpu().eval()

    @torch.inference_mode()
    def encode(texts):
        counts = []
        blocks = []
        for start in range(0, len(texts), 32):
            check()
            group = texts[start : start + 32]
            tokens = tokenizer(group, truncation=False, padding=False, verbose=False)[
                "input_ids"
            ]
            counts.extend(map(len, tokens))
            batch = tokenizer(
                group,
                truncation=True,
                max_length=512,
                padding=True,
                return_tensors="pt",
            )
            mask = batch["attention_mask"]
            if not np.array_equal(
                mask.sum(1).numpy(), np.minimum(list(map(len, tokens)), 512)
            ):
                raise ValueError("unexpected encoder truncation")
            hidden = model(**batch).last_hidden_state
            pooled = (hidden * mask[:, :, None]).sum(1) / mask.sum(1, keepdim=True)
            blocks.append(torch.nn.functional.normalize(pooled, dim=1).numpy())
        return np.vstack(blocks), np.asarray(counts)

    return encode


def verify_roles(points, keys, assignment, fold):
    """Only the original evaluation components may be held out in this fold."""
    sets = []
    for role in ("fit", "tune", "test"):
        used = points[keys[f"{fold}-None-{role}"]]
        if any(assignment.get(int(i), (-1, -1))[0] != g for i, _, g, _ in used):
            raise ValueError("speech and text component keys differ")
        sets.append(set(used[:, 2]))
    fit, tune, test = sets
    target = {g for g, f in assignment.values() if f == fold}
    inner = {g for g, f in assignment.values() if f == (fold + 1) % 5}
    if (
        test != target
        or tune != inner
        or fit != {g for g, _ in assignment.values()} - target - inner
    ):
        raise ValueError("acoustic fold leakage")


def load_teachers(root, support, assignment):
    path = root / "temporal" / support["binding"] / "seamless"
    evidence = support["sources"]["seamless"]
    if (
        len(evidence["folds"]) != 5
        or lane.pin(path / "keys.npz") != evidence["addresses"]
    ):
        raise ValueError("wrong support draws")
    result = []
    with np.load(path / "keys.npz", allow_pickle=False) as keys:
        for fold, k in enumerate(evidence["fittedSizes"]):
            verify_roles(keys["points"], keys, assignment, fold)
            filename = path / f"fit-{fold}-None.npz"
            if lane.pin(filename) != evidence["folds"][f"{fold}-None"]:
                raise ValueError("wrong speech map")
            with np.load(filename, allow_pickle=False) as row:
                model = {
                    key: row[key]
                    for key in ("center", "matrix", "directions", "mu", "scale")
                }
            if model["directions"].shape != (k, 16) or model["matrix"].shape != (
                3072,
                16,
            ):
                raise ValueError("wrong speech map shape")
            result.append(model)
    if len(result) != 5:
        raise ValueError("missing fold map")
    return result


def side_features(texts, keys, encode, read_low, teachers, route):
    selected, intervals = student.clocks(keys)
    low = read_low(selected)
    features, counts = encode(texts)
    return {
        "keys": keys,
        "features": features,
        "counts": counts,
        **{
            f"target{i}": student.targets(model, low, intervals, route)
            for i, model in enumerate(teachers)
        },
    }


def validate_side(row, keys, teachers, route):
    x = row["features"]
    if (
        not np.array_equal(keys, row["keys"])
        or x.shape != (len(keys), 384)
        or not np.isfinite(x).all()
        or not np.allclose(np.linalg.norm(x, axis=1), 1, rtol=0, atol=1e-5)
        or row["counts"].shape != (len(keys),)
        or (row["counts"] < 2).any()
    ):
        raise ValueError("clause cache changed")
    for i, model in enumerate(teachers):
        y = row[f"target{i}"]
        if y.shape != (len(keys), len(model["directions"])):
            raise ValueError("fold target shape mismatch")
        student.validate(y, route)


def clauses(root, folder, link, route, support, encode, check, report):
    from r45_tp259_bind import read_file
    from r47_laugh import roster

    base, records, ids = roster(root, check)
    source = root / "wave125" / "seamless"
    if lane.pin(source / "index.json") != support["sources"]["seamless"]["sourceIndex"]:
        raise ValueError("speech bank changed")
    inventory = lane.read(source / "index.json")
    if len(inventory) != 1652 or len(records) != 1652:
        raise ValueError("wrong source inventory")
    first = [ids[rec["key"]] for rec in records if ids[rec["key"]][2]]
    groups = {g: i for i, g in enumerate(sorted({group for _, group, _ in first}))}
    folds = split(np.arange(len(groups)))
    assigned = {i: (groups[group], int(folds[groups[group]])) for i, group, _ in first}
    if len(assigned) != 481 or len(groups) != 27:
        raise ValueError("changed roster")
    teachers = load_teachers(root, support, assigned)
    losses = Counter()
    pins = {}
    data = []
    for pos, (index, (g, fold)) in enumerate(sorted(assigned.items())):
        check()
        spec = records[index]["files"]["transcript"]
        keep = []
        for disposition, item in student.segments(
            read_file(base, spec), inventory[index][2]
        ):
            losses[disposition] += 1
            if item is not None:
                keep.append(item)
        if not keep:
            continue
        keys = np.array([r[:3] for r in keep], dtype=np.int64)
        x = [r[-1] for r in keep]
        dest = folder / f"side-{index:04}.npz"
        digest = temporal.digest(
            [link, index, g, fold, spec["sha256"], temporal.pin_points(keys)]
        )

        def low(t, i=index):
            addresses = np.column_stack((np.full(len(t), i), t))
            return materialize(source, inventory, addresses, check)["low"]

        def create(texts=x, addresses=keys, get=low, g=g, fold=fold):
            return dict(
                side_features(texts, addresses, encode, get, teachers, route),
                component=g,
                fold=fold,
            )

        row = part(dest, digest, create)
        validate_side(row, keys, teachers, route)
        if int(row["component"]) != g or int(row["fold"]) != fold:
            raise ValueError("cached component mismatch")
        pins[str(index)] = lane.pin(dest)
        row.update(
            side=np.full(len(keys), index),
            component=np.full(len(keys), g),
            fold=np.full(len(keys), fold),
        )
        data.append(row)
        if (pos + 1) % 10 == 0:
            report(
                phase="alignment", sides=pos + 1, total=len(first), used=losses["used"]
            )
    if sum(losses.values()) != 17689 or not data:
        raise ValueError("unexpected transcript inventory")
    joined = {k: np.concatenate([r[k] for r in data]) for k in data[0]}
    if (
        len(np.unique(joined["component"])) != 27
        or len(joined["side"]) != losses["used"]
    ):
        raise ValueError("incomplete component coverage")
    return joined, dict(losses), pins


def evaluate(folder, link, joined, route, check, report, *, replay_only=False):
    x = joined["features"].astype(float)
    g, folds = joined["component"], joined["fold"]
    pairs = np.full((len(x), 2), np.nan)
    fits = []
    for fold in range(5):
        check()
        y = joined[f"target{fold}"]
        dest = folder / f"head-{fold}.npz"

        def learn(y=y, fold=fold):
            if replay_only:
                raise ValueError("refit forbidden during verification")
            return student.fold_model(x, y, g, folds, fold, route, check)

        saved = part(dest, temporal.digest([link, fold, route]), learn)
        losses, summary = student.replay(saved, x, y, g, folds, fold, route)
        pairs[folds == fold] = losses
        fits.append({**summary, "pin": lane.pin(dest)})
        report(phase="held text", done=fold + 1, total=5)
    return {
        "loss": "KL" if route == "discrete" else "mean squared error",
        "comparison": student.paired_summary(pairs, g),
        "fits": fits,
    }


def run(w, root, check):
    block, plan = temporal.worker(root)
    if plan.get("phase") != stage.PHASE or plan["units"] != [stage.UNIT]:
        raise ValueError("projection requires its own recorded phase")
    protocol = Path("docs/exchange/r49/dec30a/PROJECTION.md")
    if lane.pin(protocol) != PROTOCOL:
        raise ValueError("unregistered study phase")
    check()
    route, support = temporal.verified_target(root, check)
    parent = stage.result_path(root, stage.UNIT)
    if stage.verified(root, stage.UNIT) != support or plan["supportPin"] != lane.pin(
        parent
    ):
        raise ValueError("changed parent")
    # Only the signed empirical branch may reach the model and transcripts.
    encode = encoder(w.parent / "readers/models/minilm", check)
    link = temporal.digest(
        [PROTOCOL, INTAKE, plan["supportPin"], route, plan["scripts"]]
    )
    folder = root / "projection" / link
    folder.mkdir(parents=True, exist_ok=True)

    def report(**status):
        lane.write(block / "progress.json", {"unit": stage.UNIT, **status})

    joined, counts, pins = clauses(
        root, folder, link, route, support, encode, check, report
    )
    joint = temporal.digest([link, pins])
    score = evaluate(folder, joint, joined, route, check, report)
    roster = folder / "manifest.json"
    manifest = {"binding": link, "files": pins, "headBinding": joint}
    if not roster.exists():
        lane.write(roster, manifest)
    if lane.read(roster) != manifest:
        raise ValueError("wrong side cache manifest")
    return {
        **score,
        "phase": stage.PHASE,
        "support": plan["supportPin"],
        "protocol": PROTOCOL,
        "binding": link,
        "route": route,
        "counts": counts,
        "usedSides": len(pins),
        "encoder": WEIGHT,
        "intake": INTAKE,
        "manifest": lane.pin(roster),
        "temperature": student.TEMPERATURE if route == "discrete" else None,
        "positions": 512,
        "over256": int((joined["counts"] > 256).sum()),
        "truncated": int((joined["counts"] > 512).sum()),
        "distilled": True,
        "liveQualified": False,
        "partnerClaim": False,
        "primaryClaim": False,
    }


def verify_result(root, check):
    """Authenticate a released phase and replay paired scores with no raw recordings or fit."""
    receipt = stage.verified(root, stage.UNIT, stage.PHASE)
    support = stage.verified(root, stage.UNIT)
    if (
        receipt["support"] != lane.pin(stage.result_path(root, stage.UNIT))
        or receipt["protocol"] != PROTOCOL
        or receipt["encoder"] != WEIGHT
        or receipt["intake"] != INTAKE
        or receipt["positions"] != 512
        or receipt["phase"] != stage.PHASE
        or not receipt["distilled"]
        or not support["empirical"]
        or not support["bank"]["passed"]
        or receipt["route"] != temporal.route(support["sources"])
        or receipt["route"] != support["eligibleTarget"]
        or receipt["liveQualified"]
        or receipt["primaryClaim"]
        or receipt["partnerClaim"]
    ):
        raise ValueError("invalid text phase binding")
    route = receipt["route"]
    folder = root / "projection" / receipt["binding"]
    manifest = folder / "manifest.json"
    if lane.pin(manifest) != receipt["manifest"]:
        raise ValueError("wrong text manifest")
    index = lane.read(manifest)
    link = index["headBinding"]
    if (
        index["binding"] != receipt["binding"]
        or len(index["files"]) != receipt["usedSides"]
        or temporal.digest([index["binding"], index["files"]]) != link
    ):
        raise ValueError("invalid aligned file chain")
    directory = root / "temporal" / support["binding"] / "seamless"
    if lane.pin(directory / "keys.npz") != support["sources"]["seamless"]["addresses"]:
        raise ValueError("changed support draw")
    with np.load(directory / "keys.npz", allow_pickle=False) as src:
        labels = {}
        for fold in range(5):
            points = src["points"][src[f"{fold}-None-test"]]
            for _, _, g, _ in points:
                if labels.setdefault(g, fold) != fold:
                    raise ValueError("repeated test group")
    # Recover the saved numeric side-to-component map without accessing any text.
    rows = []
    for i in sorted(map(int, index["files"])):
        check()
        path = folder / f"side-{i:04}.npz"
        if lane.pin(path) != index["files"][str(i)]:
            raise ValueError("changed text cache")
        with np.load(path, allow_pickle=False) as stored:
            g = int(stored["component"])
            if labels.get(g) != int(stored["fold"]):
                raise ValueError("text fold mismatch")
            row = {
                k: stored[k]
                for k in ("features", "counts", *(f"target{j}" for j in range(5)))
            }
            n = len(row["features"])
            row.update(component=np.full(n, g), fold=np.full(n, labels[g]))
            rows.append(row)
    joined = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}
    if (
        len(joined["component"]) != receipt["counts"]["used"]
        or len(set(joined["component"])) != 27
        or receipt["over256"] != int((joined["counts"] > 256).sum())
        or receipt["truncated"] != int((joined["counts"] > 512).sum())
    ):
        raise ValueError("changed projection coverage")
    for f, row in enumerate(receipt["fits"]):
        if lane.pin(folder / f"head-{f}.npz") != row["pin"]:
            raise ValueError("changed prediction file")
    if len(receipt["fits"]) != 5:
        raise ValueError("missing projection fold")
    received = evaluate(
        folder, link, joined, route, check, lambda **kw: None, replay_only=True
    )
    if any(receipt[k] != value for k, value in received.items()):
        raise ValueError("text score replay mismatch")
    return receipt
