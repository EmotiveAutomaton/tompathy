"""TP235. A local generated-menu demonstration. No requests execute a model or persist an edit."""

import argparse
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "research/dec19c"
WEEK = ROOT / ".local/week-20261129"
PIN = "ed718e82d77eb7296a1a6c38152f986866581e380853c15a24aafcfba6e63ac5"
# Block 182's verified, private result. A changed score file paired with a
# changed local receipt must not turn into a new model in the practice UI.
FIT_PIN = "781aac8078959e8203ce065dcd00777992a92b88544a346603d38fa11dcf38a9"
CASES = [
    "this",
    "the night shift",
    "the next review",
    "the Saturday pickup",
    "the workshop",
    "the team lunch",
    "the school run",
    "the guest list",
    "the rehearsal",
    "the budget",
    "the class",
    "the presentation",
    "the tour",
    "the visit",
    "the launch",
    "the application",
    "the morning call",
    "the newsletter",
    "the draft",
    "the interview",
    "the tasting",
    "the archive",
    "the proposal",
    "the fundraiser",
]


def bank():
    rows = []
    for i, s in enumerate(CASES):
        task = "take this on" if not i else "handle " + s
        draft = f"I can't {task}."
        menu = [
            draft,
            "Thanks for asking. " + draft,
            "I'm grateful you thought of me. " + draft + " I hope it goes well.",
            f"I can {task}.",
            draft + " Please make other arrangements.",
        ]
        rows.append(
            {
                "draft": draft,
                "menu": menu,
                "prefix": draft,
                "genre": "nonfiction",
                "requested": True,
                "start": 0,
                "open": 0,
            }
        )
    return rows


def fit(w, name, dest, check):
    import word_table_lane as lane
    from scipy.special import softmax
    from w39_dec18b_selector import features, records, study
    from w39_dec19c import digest

    assert name == "TP235-fit" and lane.pin(w / "cards/TP229-click/oof.npz") == PIN
    rows = records(w)
    tr = np.array([r["fold"] == "train" for r in rows])
    y = np.array([r["y"] for r in rows])
    check()
    g, o, _ = features(rows)
    a = study(
        np.stack([np.zeros_like(g), g], 1).reshape(2 * len(g), -1),
        (y > 0).astype(int),
        tr,
    )[1]
    b = study(o, (y - 1).clip(0), tr & (y > 0))[1]
    check()
    samples = bank()
    x, z, _ = features(samples)
    gate = softmax(np.c_[np.zeros(len(x)), x @ a], axis=1)
    choices = softmax((z @ b).reshape(-1, 5), axis=1)
    prob = np.c_[gate[:, 0], gate[:, 1, None] * choices]
    independent = []
    for row in samples:
        prefix = set(row["prefix"].casefold().split())
        measures = []
        for t in row["menu"]:
            words = set(t.casefold().split())
            measures.append(
                [
                    len(t) / 200,
                    len(words & prefix) / max(len(words), 1),
                    float(t.endswith("?")),
                    float(t.endswith(".")),
                ]
            )
        sel = softmax(b[:5] + np.array(measures) @ b[5:])
        yes = 1 / (
            1
            + np.exp(
                -np.array([1, 0, 1, 0, len(row["prefix"]) / 512, *np.mean(measures, 0)])
                @ a
            )
        )
        independent.append([1 - yes, *(sel * yes)])
    np.testing.assert_allclose(prob, independent, atol=1.0e-12)
    model = dest / "head.npz"
    np.savez(model, gate=a, options=b)
    scores = dest / "demo.json"
    lane.write(
        scores,
        {"bank": digest(samples), "scores": prob.tolist(), "model": lane.pin(model)},
    )
    return {
        "head": lane.pin(model),
        "demo": lane.pin(scores),
        "parent": PIN,
        "rows": [[len(samples), int(tr.sum()), float(np.max(abs(prob - independent)))]],
        "columns": ["cases", "training displays", "maximum discrepancy"],
    }


def data(w=WEEK):
    import word_table_lane as lane
    from w39_dec19c import digest

    cases = bank()
    default = {"mode": "Rules only · no fitted forecast", "model": None, "scores": None}
    try:
        f = w / "cards/TP229-click/oof.npz"
        if lane.pin(f) != PIN:
            raise ValueError("Changed source")
        d = w / "cards/TP235-fit"
        if (d / "result.json").exists():
            if lane.pin(d / "result.json") != FIT_PIN:
                raise ValueError("Unrecognized fit receipt")
            rec = lane.read(d / "result.json")
            if rec["parent"] != PIN or rec["demo"] != lane.pin(d / "demo.json"):
                raise ValueError("Changed demonstration scores")
            doc = lane.read(d / "demo.json")
            if doc["bank"] != digest(cases) or not (
                doc["model"] == rec["head"] == lane.pin(d / "head.npz")
            ):
                raise ValueError("Changed case bank or fitted weights")
            rates = np.asarray(doc["scores"])
            mode = "Two-part writer model · transfer to invented replies"
            pin = doc["model"]
        else:
            # This is a display of previously stored position probabilities, never a content score.
            with np.load(f, allow_pickle=False) as z:
                prior = z["prob"][:, 0].mean(0)
            rates = np.tile(prior, (24, 1))
            mode = "Display-position baseline · ignores wording"
            pin = PIN
        if not (
            rates.shape == (24, 6)
            and np.isfinite(rates).all()
            and np.allclose(rates.sum(1), 1)
            and np.all(rates >= 0)
        ):
            raise ValueError("Invalid probabilities")
        default = {"mode": mode, "model": pin, "scores": rates.tolist()}
    except (AssertionError, ValueError, OSError, KeyError):
        pass
    return dict(cases=cases, **default)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", choices=["127.0.0.1"], default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--rules-only", action="store_true")
    args = ap.parse_args()
    obj = (
        data()
        if not args.rules_only
        else {
            "cases": bank(),
            "model": None,
            "scores": None,
            "mode": "Rules only · no fitted forecast",
        }
    )
    paths = {
        "/": ("text/html", "index.html"),
        "/editor.css": ("text/css", "editor.css"),
        "/editor.js": ("text/javascript", "editor.js"),
        "/practice": ("application/json", None),
    }

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            if (
                self.path not in paths
                or self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}"
            ):
                self.send_error(404)
                return
            kind, file = paths[self.path]
            raw = (
                (WEB / file).read_bytes()
                if file
                else json.dumps(obj, allow_nan=False).encode()
            )
            self.send_response(200)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'none'; img-src 'self' data:",
            )
            self.end_headers()
            self.wfile.write(raw)

    with HTTPServer((args.host, args.port), Handler) as server:
        print(f"http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
