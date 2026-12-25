"""Local intake and tensor metadata only, without response labels or model downloads."""

import word_table_lane as lane
from safetensors import safe_open

HOST = "W"
NEEDS = ("TP258-bind",)
TAGS = ("achievement", "affiliation", "power")


def run(w, root, check):
    out = {}
    for tag in TAGS:
        check()
        folder = w.parent / "readers/models" / tag
        manifest = folder / "intake.json"
        if not manifest.is_file():
            out[tag] = {"eligible": False, "reason": "missing intake"}
            continue
        info = lane.read(manifest)
        for f, h in info["files"].items():
            check()
            assert (folder / f).resolve().is_relative_to(folder.resolve())
            assert lane.pin(folder / f) == h
        config = lane.read(folder / "config.json")
        assert (
            config["model_type"] == "roberta"
            and config["num_hidden_layers"] == 24
            and config["hidden_size"] == 1024
        )
        with safe_open(folder / "model.safetensors", framework="np") as m:
            names = set(m.keys())
            for i in range(24):
                k = f"roberta.encoder.layer.{i}.attention.self.query.weight"
                assert k in names and tuple(m.get_slice(k).get_shape()) == (1024, 1024)
        out[tag] = {
            "eligible": True,
            "manifest": lane.pin(manifest),
            "weights": info["files"]["model.safetensors"],
            "depth": 24,
            "width": 1024,
            "revision": info["revision"],
        }
    return {"eligible": all(v["eligible"] for v in out.values()), "encoders": out}
