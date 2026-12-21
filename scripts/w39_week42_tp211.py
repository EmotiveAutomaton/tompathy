"""TP211 stage one. Inspect the installed reader and check geometry on invented arrays.

No model download, reply generation, activation modification or steering comparison.
The only resident-reader API calls here are for local installation metadata.
"""

import hashlib
import importlib.util
import math
import os
import time
from pathlib import Path

import numpy as np

CHANNELS = ("RAGE", "FEAR", "SADNESS", "SHAME", "CARE", "SEEKING")
LABELS = CHANNELS + ("neutral", "pleasant", "unpleasant", "stirred", "calm")
READER = "qwen3.5:9b"
READER_PIN = "56671c2ab9385f9cfcb404638e32cd62d88e3501d44822208363c010179a3c90"
Q93_PIN = "a26ae6930664631105288d59db2403898c3ac2f9685e25e3a99b88c37370f26b"
OPENINGS = ("Yes", "No")
RANDOM_COUNT = 200


def split_scenes(names):
    """All eleven variants of a situation travel together."""
    if len(names) != 60 or len(set(names)) != 60:
        raise ValueError("Expected 60 distinct settings")
    return sorted(
        names, key=lambda s: hashlib.sha256(("TP211:scene:" + s).encode()).digest()
    )


def check_passages(text):
    lines = text.splitlines()
    if lines[0].split("\t") != ["scene", *LABELS]:
        raise ValueError("Wrong passage columns")
    seen = set()
    scenes = []
    for line in lines[1:]:
        scene, *items = line.split("\t")
        if len(items) != len(LABELS) or not scene.isidentifier():
            raise ValueError("Wrong passage layout")
        for item in items:
            key = " ".join(item.casefold().split())
            if key in seen or not item.startswith("I ") or not item.endswith("."):
                raise ValueError("Repeated or invalid first-person passage")
            if len(item.split()) > 32:
                raise ValueError("Long passage")
            seen.add(key)
        scenes.append(scene)
    order = split_scenes(scenes)
    return {"fit": order[:40], "held": order[40:], "passages": len(seen)}


def unit_directions(x):
    """Fit on a [scene, label, feature] array for a single layer."""
    a = np.asarray(x, dtype=np.float64)
    if a.ndim != 3 or a.shape[1] != len(LABELS) or not np.isfinite(a).all():
        raise ValueError("Invalid activation panel")
    means = a.mean(axis=0)
    centers = means[:6] - means[6]
    axes = np.stack([means[7] - means[8], means[9] - means[10]])
    corners = []
    for k in range(6):
        rivals = np.delete(centers, k, axis=0)
        span = np.vstack([axes, rivals]).T
        raw = centers[k] - rivals.mean(axis=0)
        corner = raw - span @ np.linalg.lstsq(span, raw, rcond=None)[0]
        if np.linalg.norm(corner) <= 1e-10 * max(1.0, np.linalg.norm(raw)):
            raise ValueError("No separately identifiable corner")
        corners.append(corner)
    return centers, np.stack(corners)


def auc_columns(positive, negative):
    diff = positive[:, None, :] - negative[None, :, :]
    return ((diff > 0) + 0.5 * (diff == 0)).mean(axis=(0, 1))


def layer_check(fit, held, seed):
    """Return estimates and equal-norm controls. No threshold or selected layer."""
    if fit.shape[:2] != (40, 11) or held.shape != (20, 11, fit.shape[-1]):
        raise ValueError("Expected 40 fit scenes and 20 held scenes")
    if not np.isfinite(held).all():
        raise ValueError("Nonfinite held activations")
    centers, corners = unit_directions(fit)
    rng = np.random.default_rng(seed)
    out = {}
    for i, label in enumerate(CHANNELS):
        c, d = centers[i], corners[i]
        row = {"cosine": float(c @ d / (np.linalg.norm(c) * np.linalg.norm(d)))}
        pos = held[:, i]
        neg = np.delete(held[:, :6], i, axis=1).reshape(-1, len(c))
        for kind, axis in (("center", c), ("corner", d)):
            null = rng.normal(size=(RANDOM_COUNT, len(axis)))
            null *= np.linalg.norm(axis) / np.linalg.norm(null, axis=1, keepdims=True)
            matrix = np.vstack([axis, null]).T
            scores = auc_columns(pos @ matrix, neg @ matrix)
            row[kind] = {
                "auc": float(scores[0]),
                "randomAtLeast": int((scores[1:] >= scores[0]).sum()),
                "randomMean": float(scores[1:].mean()),
                "randomMax": float(scores[1:].max()),
                "randomCount": RANDOM_COUNT,
            }
        out[label] = row
    return out


def token_gradient(logits, activation, yes, no):
    """Gradient of the log-odds contrast for two fixed first-token IDs."""
    import torch

    if (
        logits.ndim != 1
        or yes == no
        or not (0 <= min(yes, no) <= max(yes, no) < len(logits))
    ):
        raise ValueError("Two distinct vocabulary entries required")
    (gradient,) = torch.autograd.grad(logits[yes] - logits[no], activation)
    return gradient.detach().cpu().double().numpy()


def matched_controls(axis, gradient, seed):
    """Draw alternatives with the same length and signed first-order projection."""
    a, g = (np.asarray(v, dtype=np.float64) for v in (axis, gradient))
    if a.shape != g.shape or a.ndim != 1 or len(a) < 3:
        raise ValueError("Invalid dimension")
    if not np.isfinite([a, g]).all() or min(np.linalg.norm(g), np.linalg.norm(a)) == 0:
        raise ValueError("Invalid axis or gradient")
    q = g / np.linalg.norm(g)
    parallel = q * (a @ q)
    radius = np.linalg.norm(a - parallel)
    if radius <= 1e-10 * np.linalg.norm(a):
        raise ValueError("No nontrivial matched random directions")
    z = np.random.default_rng(seed).normal(size=(RANDOM_COUNT, len(a)))
    z -= np.outer(z @ q, q)
    return parallel + z * (radius / np.linalg.norm(z, axis=1, keepdims=True))


def fixture():
    """Only known-answer array checks. No real activations or generated answers."""
    import torch

    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    basis = np.eye(16)
    means = np.vstack(
        [basis[:6], np.zeros(16), basis[6], -basis[6], basis[7], -basis[7]]
    )
    means[:6] += 0.25 * basis[6] + 0.4 * basis[7]
    x = np.tile(means, (60, 1, 1))
    _, corners = unit_directions(x[:40])
    np.testing.assert_allclose(corners, basis[:6], atol=1e-12)
    rows = layer_check(x[:40], x[40:], 211)
    if any(r[k]["auc"] != 1 for r in rows.values() for k in ("center", "corner")):
        raise ValueError("Known ordering was lost")
    tie = auc_columns(np.zeros((2, 1)), np.zeros((3, 1)))
    np.testing.assert_allclose(tie, [0.5])
    h = torch.linspace(-0.4, 0.6, 16, dtype=torch.double, requires_grad=True)
    # Toy vocabulary with three entries. Subtracting log probabilities must
    # cancel the common normalizer, including the unrelated third entry.
    toy = torch.stack([h[0] + h[1] ** 2, h[3] - h[5], h.sum()]).log_softmax(0)
    grad = token_gradient(toy, h, 0, 1)
    expected = basis[0] + 2 * h[1].item() * basis[1] - basis[3] + basis[5]
    np.testing.assert_allclose(grad, expected, atol=1e-12)
    draws = matched_controls(corners[0], grad, 211)
    norm_error = float(
        abs(np.linalg.norm(draws, axis=1) - np.linalg.norm(corners[0])).max()
    )
    proj_error = float(abs(draws @ grad - corners[0] @ grad).max())
    if (
        not math.isfinite(norm_error + proj_error)
        or max(norm_error, proj_error) > 1e-12
    ):
        raise ValueError("Gradient controls differ")
    return {
        "knownOrder": 12,
        "tie": 0.5,
        "controls": len(draws),
        "normError": norm_error,
        "projectionError": proj_error,
        "gradientError": float(abs(expected - grad).max()),
    }


def binding():
    """The local inference service is used only for installed-tag metadata."""
    import word_table_lane as lane

    tags = lane.core.api("tags", timeout=8)["models"]
    if not any(m["name"] == READER and m["digest"] == READER_PIN for m in tags):
        raise ValueError("Installed tag changed")
    t = lane.core.api("show", {"model": READER}, timeout=15)
    meta = t["model_info"]
    arch = meta["general.architecture"]
    location = next(
        (s[5:] for s in t["modelfile"].splitlines() if s.startswith("FROM ")), ""
    )
    path = Path(location)
    raw_access = False
    if path.is_absolute() and path.name.startswith("sha256-"):
        try:
            with path.open("rb") as inp:
                raw_access = inp.read(4) == b"GGUF"
        except (FileNotFoundError, PermissionError):
            pass
    hf = Path("/srv/open/hf/hub")
    if not os.access(hf, os.R_OK | os.X_OK):
        raise PermissionError("Shared cache inventory unavailable")
    candidates = [
        p
        for p in hf.iterdir()
        if p.name.lower().startswith("models--")
        and "qwen" in p.name.lower()
        and "9b" in p.name.lower()
    ]
    features = sorted(t.get("capabilities", []))
    if (
        raw_access
        or candidates
        or any("activ" in s or "gradient" in s for s in features)
    ):
        raise RuntimeError(
            "Inspect newly available activation interface before proceeding"
        )
    return {
        "model": READER,
        "digest": READER_PIN,
        "layers": meta[arch + ".block_count"],
        "width": meta[arch + ".embedding_length"],
        "quantization": t["details"]["quantization_level"],
        "format": t["details"]["format"],
        "capabilities": features,
        "ggufReadable": raw_access,
        "hfCandidates": len(candidates),
        "ggufModule": importlib.util.find_spec("gguf") is not None,
        "runtime": lane.core.api("version", timeout=8)["version"],
        "activationSeconds": None,
        "modelPasses": 0,
        "steering": False,
    }


def answer_unit(w, root, check, name):
    import word_table_lane as lane

    check()
    if name != "TP211-bind" or lane.pin(w / "jobs/Q93/done.json") != Q93_PIN:
        raise ValueError("Unknown unit or unverified predecessor")
    start = time.monotonic()
    result = binding()
    result["metadataSeconds"] = time.monotonic() - start
    check()
    result["syntheticChecks"] = fixture()
    return result
