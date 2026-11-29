"""Round 38 one-card CPU dispatcher, using the original counted admission and exit witness."""

import argparse
import importlib.util
import json
import math
import numbers
import os
import subprocess
import sys
import time
from pathlib import Path

from day_cpu_cards import PREVIOUS, RECOVERY

ROOT = Path.cwd()
DAY = ROOT / ".local/day-20261128"
PACKET = ROOT / "TOMPATHY_0.3_ENGINE_ONE_DAY_PACKET_2026-11-28.md"
LIMIT = 1795968000
for env in (
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
):
    os.environ[env] = "2"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from word_table_lane import identity, lease, now, pin, read, write


def differences(first, second, path="result"):
    if (
        isinstance(first, dict)
        and isinstance(second, dict)
        and first.keys() == second.keys()
    ):
        return [
            v
            for key in first
            for v in differences(first[key], second[key], path + "." + key)
        ]
    if (
        isinstance(first, list)
        and isinstance(second, list)
        and len(first) == len(second)
    ):
        return [
            v
            for i, (a, b) in enumerate(zip(first, second, strict=True))
            for v in differences(a, b, f"{path}[{i}]")
        ]
    if isinstance(first, numbers.Real) and isinstance(second, numbers.Real):
        if (
            math.isfinite(first)
            and math.isfinite(second)
            and abs(first - second) <= 0.001
        ):
            return []
    elif first == second:
        return []
    return [path]


def check(card="TP81"):
    if time.time() >= LIMIT or any(
        (p / "STOP").is_file()
        for p in (
            DAY,
            DAY / (card + "-a"),
            ROOT / ".local/rapid-20261127",
            ROOT / ".local/week-20261122",
        )
    ):
        raise RuntimeError("Owner stop or cutoff")


def run_builds(card, out, guard_card):
    import numpy as np

    if card == "DU-standing-inputs":
        from day_standing_prefix import run

        return run(out, guard_card)
    if card == "TP67-agency-prefix":
        from day_agency_prefix import run

        return run(out, guard_card)
    if card == "TP74-chat-prefix":
        from day_earned import run

        return run(out, guard_card)
    if card == "TP77-standing-extension":
        from day_standing_extension import run

        return run(out, guard_card)
    if card == "TP88-bw":
        from day_need_bw import run

        return run(out, guard_card, read(DAY / (card + "-plan.json")))
    if card in ("TP84-marks", "TP84-marks-late"):
        from day_loss_marks import run

        return run(out, guard_card, PREVIOUS[card])
    if card in ("TP77-event-ratings", "TP77-event-ratings-late"):
        from day_event_agreement import run

        return run(out, guard_card)
    if card == "TP77-forum-sentences":
        from day_forum_agreement import run

        return run(out, guard_card)
    if card in ("TP84-mark-rosters", "TP84-mark-rosters-late"):
        from day_loss_rosters import run

        return run(out, guard_card)
    if card == "TP88-discrimination-resume":
        from day_need_discrimination_inputs import run

        return run(out, guard_card, read(DAY / (card + "-plan.json")))
    if card == "TP88-discrimination":
        from day_need_discrimination_inputs import run

        return run(out, guard_card)
    if card in ("TP82-marks", "TP82-marks-resume"):
        from day_mark_cells_inputs import run

        return run(out, guard_card)

    if card in RECOVERY:
        if RECOVERY[card] == "TP87-held-controls":
            from day_group_held import bank

            return bank(out, guard_card, read(DAY / (card + "-plan.json")))
        if RECOVERY[card] == "TP87-held-tables":
            from day_group_held_summary import run

            return run(out, guard_card, PREVIOUS[card])
        if RECOVERY[card] == "TP82-short-tags":
            from day_keys_cells import run

            return run(out, guard_card, PREVIOUS[card])
        card = RECOVERY[card]
    if card == "TP87-held-inputs":
        from day_group_held import stage

        return stage(out, guard_card)

    if card == "TP87-held-controls":
        from day_group_held import bank

        return bank(out, guard_card)

    if card == "TP87-held-tables":
        from day_group_held_summary import run

        return run(out, guard_card)

    if card == "TP90":
        from day_channel_repeat import run

        return run(out, guard_card)

    if card == "TP82-tag-inputs":
        from day_keys_inputs import prepare

        return prepare(out, guard_card)

    if card == "TP82-blog-inputs":
        from day_blog_keys_inputs import run

        return run(out, guard_card)

    if card == "TP82-blog":
        from day_blog_keys import run

        return run(out, guard_card)

    if card == "TP84-tag":
        from day_loss_need import run

        return run(out, guard_card)

    if card == "TP82-short-tags":
        from day_keys_cells import run

        return run(out, guard_card)

    if card == "TP87-components":
        from day_group_components import run

        return run(out, guard_card)

    if card in ("TP87-channel-inputs", "TP87-channel-inputs-confirm"):
        from day_group_channel_inputs import run

        return run(out, guard_card, continued=card.endswith("-confirm"))

    if card in ("TP87-links", "TP87-linear-map"):
        from day_group_links import run

        return run(out, guard_card, map_only=card == "TP87-linear-map")

    if card == "TP80-confirm":
        from day_topic_resume import resume

        return resume(out, guard_card)

    if card == "TP80":
        from day_topic_results import run

        return run(out, guard_card)

    if card in ("TP88-agreement", "TP88-agreement-confirm"):
        from day_need_agreement import run

        return run(out, guard_card)

    if card in ("TP86-inputs", "TP86-inputs-b"):
        from day_surprise_inputs import stage

        if card == "TP86-inputs-b":
            stopped = DAY / "TP86-inputs-a"
            plan = read(DAY / (card + "-plan.json"))
            if any(
                pin(stopped / k) != h for k, h in plan["firstAttempt"].items()
            ) or list(stopped.glob("*-raw.npz")):
                raise ValueError("Original intake attempt changed")
        return stage(out, guard_card)

    if card in ("TP81-family", "TP81-family-confirm"):
        from day_ceiling_family import run

        plan = read(DAY / (card + "-plan.json"))
        return run(out, guard_card, plan.get("preserved"))

    recovery = card == "TP86-confirm"
    independent = card in ("TP86-independent", "TP86-check")
    surprise = card in ("TP86", "TP86-confirm") or independent
    blog = card in ("TP85-blog", "TP85-blog-confirm")
    if card in ("TP83", "TP85-short") or blog or surprise:
        if card == "TP83":
            from day_doing_a import build as first
            from day_doing_b import calculate as second
            from day_doing_inputs import prepare
        elif card == "TP85-short" or blog:
            from day_order_a import build as first
            from day_order_b import calculate as second

            if blog:
                from day_blog_order_inputs import prepare

                if card == "TP85-blog-confirm":
                    prior = DAY / "TP85-blog-a"
                    plan = read(DAY / (card + "-plan.json"))
                    if pin(DAY / "TP85-blog-plan.json") != plan["originalPlan"] or any(
                        pin(prior / k) != h for k, h in plan["preserved"].items()
                    ):
                        raise ValueError("Initial blog intake or release changed")
            else:
                from day_order_inputs import prepare
        else:
            from day_surprise_a import build as first
            from day_surprise_b import calculate as second
            from rapid_cpu_dispatch import confirmed
        inbox = DAY / "TP86-inputs-b-a" if surprise else out
        if surprise:
            source = dict(
                read(inbox / "receipt.json")["source"],
                intakeReceiptPin=confirmed(inbox),
            )
            if independent:
                prior = DAY / "TP86-confirm-a"
                cfg = read(DAY / (card + "-plan.json"))
                if (
                    cfg["priorPlan"] != pin(DAY / "TP86-confirm-plan.json")
                    or any(pin(prior / k) != h for k, h in cfg["preserved"].items())
                    or read(prior / "input.json") != source
                ):
                    raise ValueError("Completed first analysis changed")
            if recovery:
                original = DAY / "TP86-a"
                cfg = read(DAY / (card + "-plan.json"))
                if (
                    pin(DAY / "TP86-plan.json") != cfg["originalPlan"]
                    or any(pin(original / k) != h for k, h in cfg["preserved"].items())
                    or read(original / "input.json") != source
                ):
                    raise ValueError("Saved TP86 source or partial outputs changed")
                # These are the first two complete members in the interrupted sorted JSON.
                partial = (original / "panel-a-envent.json.tmp").read_text("utf8")
                saved_ratings = {}
                for prefix, field in (
                    ('{"auc": ', "auc"),
                    (', "correlation": ', "correlation"),
                ):
                    if not partial.startswith(prefix):
                        raise ValueError("Unexpected incomplete TP86 record layout")
                    value, end = json.JSONDecoder().raw_decode(partial[len(prefix) :])
                    saved_ratings[field] = value
                    partial = partial[len(prefix) + end :]
        else:
            source = prepare(out, guard_card)
        files = {
            k: (inbox / (k + "-raw.npz"), v["pin"]) for k, v in source["panels"].items()
        }
        builds = (first, second)
    else:
        import day_ceiling_a
        import day_ceiling_b
        from day_ceiling_inputs import prepare

        source = prepare(out, guard_card)
        files = {"": (out / "TP81-inputs.npz", source["pin"])}
        builds = (day_ceiling_a.build, day_ceiling_b.analyze)
    write(out / "input.json", source)
    results = []
    for label, build in zip(("a", "b"), builds, strict=True):
        if independent and label == "a":
            for name in ("build-a.json", "panel-a-ed.json", "panel-a-envent.json"):
                (out / name).write_bytes((prior / name).read_bytes())
            results.append(read(out / "build-a.json"))
            continue
        tables = {}
        for panel, (file, expected) in files.items():
            guard_card()
            if pin(file) != expected:
                raise ValueError("Shared inputs changed")
            if recovery and label == "a" and panel == "ed":
                saved = original / "panel-a-ed.json"
                (out / "panel-a-ed.json").write_bytes(saved.read_bytes())
                tables[panel] = read(saved)
                continue
            with np.load(file, allow_pickle=False) as data:
                if blog:
                    tables[panel] = build(dict(data), panel, guard_card, compare=False)
                elif recovery and label == "a" and panel == "envent":
                    tables[panel] = build(
                        dict(data), panel, guard_card, saved_ratings=saved_ratings
                    )
                else:
                    tables[panel] = (
                        build(dict(data), panel, guard_card)
                        if panel
                        else build(dict(data), guard_card)
                    )
            if surprise:
                write(out / f"panel-{label}-{panel}.json", tables[panel])
        result = tables.get("", tables)
        write(out / ("build-" + label + ".json"), result)
        results.append(result)
    return source, results


def work(out, plan, card):
    from tompathy_engine.eval.back_half.resources import benchmark_priority, guard

    benchmark_priority(2)

    def guard_card():
        check(card)
        if card == "TP87-held-controls-resume":
            check("TP87-held-controls")
        if card == "TP80-confirm":
            check("TP80")
        if card == "TP87-channel-inputs-confirm":
            check("TP87-channel-inputs")
        guard()

    spec = importlib.util.spec_from_file_location(
        "counted", Path(__file__).with_name("engine-two-day-job.py")
    )
    counted = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(counted)
    if out.exists():
        raise FileExistsError("Preserve earlier attempt")
    out.mkdir()
    try:
        with counted.lease(
            ROOT.parent / "SoundingLine/sounding-line", out, card="ToMpathy-" + card
        ):
            guard_card()
            source, results = run_builds(card, out, guard_card)
            delta = differences(*results)
            write(out / "comparison.json", {"tolerance": 0.001, "differences": delta})
            if delta:
                raise ValueError("DZ disagreement. See comparison.json")
            guard_card()
            write(
                out / "receipt.json",
                {
                    "card": card,
                    "at": now(),
                    "source": source,
                    "registration": plan,
                    "buildA": pin(out / "build-a.json"),
                    "buildB": pin(out / "build-b.json"),
                    "comparison": pin(out / "comparison.json"),
                },
            )
            write(
                out / "complete.json", {"sourceReceiptPin": pin(out / "receipt.json")}
            )
    except Exception as exc:
        write(out / "failed.json", {"at": now(), "reason": str(exc)})
        raise


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=("serve", "work"))
    p.add_argument("plan")
    p.add_argument(
        "--card",
        choices=tuple(PREVIOUS),
        default="TP81",
    )
    args = p.parse_args()
    from rapid_cpu_dispatch import capacity
    from tompathy_engine.eval.back_half.resources import benchmark_priority

    benchmark_priority(2)
    card = args.card
    source = DAY / (card + "-plan.json")
    if pin(source) != args.plan:
        raise ValueError("Registration changed")
    cfg = read(source)
    if cfg.get("card", "TP81") != card:
        raise ValueError("Registration is for another card")
    script = Path(__file__).resolve()
    if script.parents[1].name != cfg["commit"] or pin(PACKET) != cfg["packetPin"]:
        raise ValueError("Wrong snapshot or study packet")
    for name, expected in cfg["code"].items():
        if pin(script.parents[1] / name) != expected:
            raise ValueError("Pinned CPU dependency differs: " + name)
    out = DAY / (card + "-a")

    def predecessor():
        prior_card = PREVIOUS[card]
        if prior_card is None:
            return True
        from rapid_cpu_dispatch import confirmed

        receipt = DAY / (prior_card + "-admission/complete.json")
        if not receipt.exists():
            if card == "TP77-forum-sentences":
                from day_resource_transition import resource_stop

                return resource_stop(DAY, prior_card, cfg["predecessorPlan"]) is not None
            if card.endswith("-late"):
                from day_resource_transition import ready_after_stop

                return ready_after_stop(DAY, card, cfg, args.action == "serve")
            return False
        prior = DAY / (prior_card + "-a")
        if (
            confirmed(prior) != read(receipt)["receiptPin"]
            or read(prior / "receipt.json")["registration"] != cfg["predecessorPlan"]
            or read(prior / "comparison.json")["differences"]
        ):
            raise ValueError(f"{prior_card} source or independent verification differs")
        return True

    if args.action == "work":
        if not predecessor():
            raise ValueError("Waiting for the predecessor's exit witness")
        work(out, args.plan, card)
        return
    ctl = DAY / (card + "-admission")
    ctl.mkdir(exist_ok=True)
    with lease(ctl / "observer.lock"):
        if out.exists() or (ctl / "armed.json").exists():
            raise ValueError("An admission observer or job has already been recorded")
        write(ctl / "armed.json", {"owner": identity(), "at": now(), "plan": args.plan})
        try:
            while not predecessor():
                check(card)
                time.sleep(60)
            ready_since = None
            while True:
                check(card)
                state = capacity()
                if card in RECOVERY or card in (
                    "TP77-forum-sentences",
                    "TP88-discrimination-resume",
                    "TP82-marks-resume",
                ) or card.endswith("-late"):
                    from day_held_recovery import reserve_pending_reload

                    reserve_pending_reload(state, DAY / "workstation-memory.jsonl")
                if card in RECOVERY or card in (
                    "TP88-discrimination-resume",
                    "TP82-marks-resume",
                    "TP77-forum-sentences",
                    "TP86-independent",
                    "TP86-check",
                    "TP85-blog-confirm",
                    "TP80-confirm",
                    "TP88-agreement-confirm",
                    "TP87-channel-inputs-confirm",
                    "TP87-links",
                ) or card.endswith("-late"):
                    # The previous worker coincided with a 5.58 GiB GPU reload.
                    # Demand two eligible samples a minute apart for the final attempt.
                    stamp = time.monotonic()
                    ready_since = (
                        (stamp if ready_since is None else ready_since)
                        if state["eligible"]
                        else None
                    )
                    state["continuouslySampledReadySeconds"] = (
                        0 if ready_since is None else stamp - ready_since
                    )
                write(ctl / "capacity.json", state)
                if (
                    state["eligible"]
                    and state.get("continuouslySampledReadySeconds", 60) >= 60
                ):
                    break
                time.sleep(60)
            subprocess.run(
                [sys.executable, "-B", str(script), "work", args.plan, "--card", card],
                check=True,
            )
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(ROOT / ".local/readers/verify-job.py"),
                    str(out),
                    "--exit",
                ],
                check=True,
            )
            write(
                ctl / "complete.json",
                {"at": now(), "receiptPin": pin(out / "receipt.json")},
            )
        except Exception as exc:
            if card.endswith("-late") and (out / "failed.json").is_file() and (
                out / "released.json"
            ).is_file() and not (out / "exit-verification.json").exists():
                subprocess.run(
                    [sys.executable, "-B", str(ROOT / ".local/readers/verify-job.py"), str(out), "--exit"],
                    check=True,
                )
            write(ctl / "stopped.json", {"at": now(), "error": str(exc)})
            raise


if __name__ == "__main__":
    main()
