"""Apply both registered TP85 calculations to Q30's saved scores, in place on Spark."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import day_topic_spark as host
import word_table_lane as lane

JOB = "TP85-stories"
OUT = host.DAY / (JOB + "-a")
SOURCE = "50ee468762c6507745ef66e0a99808ad832775f01078096ef88d9a0f8da0f4e1"
REG = "58f69857fbdc607a3bff1a73991d89343476c0cdecd46ba74ce6321781a768fa"
LOSS_PROTOCOL = "8c827fae297af525ff5527cd30ede1ac992c715edb3d76b8e506a75b237bf0c0"
ARCHIVE = "ab60830c449332713f981ea3a33f61573d7e59c43232a8ba84afd3fcfd510493"


def read_scores(area, stories, artifacts, check):
    import numpy as np

    size = sum(s["n"] for s in stories)
    owners = np.repeat([s["id"] for s in stories], [s["n"] for s in stories])
    positions = np.arange(size) - np.repeat(
        np.cumsum([0] + [s["n"] for s in stories[:-1]]), [s["n"] for s in stories]
    )
    scores = np.empty((size, 4))
    order = hashlib.sha256()
    for i in range(0, size, 100):
        check()
        name = f"frozen/from-{i:06d}.npz"
        with np.load(host.bound(area / name, artifacts[name]), allow_pickle=False) as f:
            end = min(size, i + 100)
            expected = [
                hashlib.sha256(f"{ident}:{j}".encode()).hexdigest()
                for ident, j in zip(owners[i:end], positions[i:end], strict=True)
            ]
            values = f["ten"]
            if (
                not np.array_equal(f["story"], owners[i:end])
                or not np.array_equal(f["position"], positions[i:end])
                or not np.array_equal(f["id"], expected)
                or values.shape != (end - i, 10)
                or not np.all(np.isfinite(values) & (values >= 0) & (values <= 1))
            ):
                raise ValueError("Sentence order, binding or frozen score differs")
            scores[i:end] = values[:, [0, 5, 6, 4]]
            for ident in expected:
                order.update(bytes.fromhex(ident))
    return scores, order.hexdigest()


def prepare(area, check):
    import numpy as np
    from day_order_math import draws

    rec = lane.read(host.bound(area / "receipt.json", SOURCE))
    release = lane.read(area / "released.json")
    owner = rec["owner"]
    if (
        rec["status"] != "complete"
        or owner["job"] != "Q30"
        or owner["registration"] != REG
        or release["owner"] != owner
        or release["exitCode"] != 0
        or not all(
            release[k] for k in ("nativeExited", "childWaited", "sharedLeaseReacquired")
        )
        or lane.read(area / "complete.json") != {"sourceReceiptPin": SOURCE}
        or rec["result"]["sourcePin"] != ARCHIVE
    ):
        raise ValueError("Unexpected Q30 source or release")
    pins = rec["artifacts"]
    stories = lane.read(host.bound(area / "stories.json", pins["stories.json"]))
    ids = [s["id"] for s in stories]
    length = np.array([s["n"] for s in stories])
    writers = np.array([s["writer"] for s in stories])
    protocol = lane.read(host.bound(area / "loss/protocol.json", LOSS_PROTOCOL))
    if (
        (len(stories), len(set(ids)), len(set(writers)), int(sum(length)))
        != (2779, 2779, 2662, 49395)
        or np.any(length < 1)
        or hashlib.sha256("\n".join(ids).encode()).hexdigest() != protocol["inputPin"]
    ):
        raise ValueError("Story roster differs")
    labels = []
    for i in range(0, len(stories), protocol["width"]):
        if i % 32 == 0:
            check()
        name = f"loss/from-{i:06d}.json"
        rows = lane.read(host.bound(area / name, pins[name]))
        expected_ids = ids[i : i + protocol["width"]]
        if [row["id"] for row in rows] != expected_ids:
            raise ValueError("Loss-answer order differs")
        for row in rows:
            mark = row["values"]
            if (
                not isinstance(mark, dict)
                or type(mark.get("loss")) is not bool
                or mark != json.loads(row["response"])
                or (mark["kind"] != "none") != mark["loss"]
            ):
                raise ValueError("Invalid saved whole-story mark")
            labels.append(mark["loss"])
    loss = np.asarray(labels)
    scores, order = read_scores(area, stories, pins, check)
    if order != rec["result"]["frozen"]["orderedPin"]:
        raise ValueError("Original ordered sentence hash differs")
    keep = length >= 2
    people, who = np.unique(writers[keep], return_inverse=True)
    census = {}
    for label, selected in (("loss", loss), ("other", ~loss)):
        census[label] = {}
        for name, cut in (
            ("one", length == 1),
            ("two", length == 2),
            ("three", length == 3),
            ("fourOrMore", length >= 4),
        ):
            mask = selected & cut
            census[label][name] = {
                "texts": int(sum(mask)),
                "writers": len(np.unique(writers[mask])),
            }
    return census, {
        "length": length[keep],
        "who": who,
        "loss": loss[keep],
        "weights": draws(len(people)).astype(np.uint16),
        "sentence": scores[np.repeat(keep, length)],
    }


def calculate(check):
    from day_order_a import build
    from day_order_b import calculate as independent

    def guarded():
        check()
        if any(
            (host.DAY / folder / "STOP").exists() for folder in ("archive", "archive-b")
        ):
            raise RuntimeError("Archive queue STOP")

    census, panel = prepare(host.DAY / "archive-b/jobs/Q30", guarded)
    lane.write(OUT / "census.json", census)
    files = {"census.json": lane.pin(OUT / "census.json")}
    for label, fn in (("a", build), ("b", independent)):
        guarded()
        result = fn(panel, "recalled", guarded, compare=False)
        name = "build-" + label + ".json"
        lane.write(OUT / name, result)
        files[name] = lane.pin(OUT / name)
    return {
        "Q30": SOURCE,
        "scores": 49395,
        "stories": 2779,
        "writers": 2662,
        "files": files,
    }


def main(job=JOB, calculation=calculate, script=__file__):
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("serve", "work"))
    parser.add_argument("registration")
    args = parser.parse_args()
    out = host.DAY / (job + "-a")
    plan = lane.read(host.bound(host.DAY / (job + ".json"), args.registration))
    folder = Path(script).resolve().parent
    if (
        plan["commit"] != folder.name
        or plan["cutoff"] != host.END
        or plan["source"] != SOURCE
    ):
        raise ValueError("Unregistered story analysis")
    for name, digest in plan["files"].items():
        host.bound(folder / name, digest)
    try:
        if args.mode == "serve":
            return host.serve(args.registration, out=out, job=job, script=script)
        return host.work(args.registration, out=out, job=job, calculate=calculation)
    except lane.Busy:
        if args.mode == "work" and not out.exists():
            return 75
        raise


if __name__ == "__main__":
    sys.exit(main())
