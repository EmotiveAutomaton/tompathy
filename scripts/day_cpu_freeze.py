"""Make a source-only TP81 snapshot. Never copy a corpus or an existing run directory."""

import argparse
import hashlib
import io
import json
import subprocess
import zipfile
from pathlib import Path

from day_cpu_cards import PREVIOUS, RECOVERY, protocol


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--card",
        choices=tuple(PREVIOUS),
        default="TP81",
    )
    card = parser.parse_args().card
    day = Path(".local/day-20261128")
    dst = day / (card + "-plan.json")
    if dst.exists():
        raise FileExistsError("Preserve the registered plan")
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    root = day / "cpu-code" / rev
    data = subprocess.check_output(
        ["git", "archive", "--format=zip", rev, "scripts", "engine/tompathy_engine"]
    )
    pins = {}
    with zipfile.ZipFile(io.BytesIO(data)) as bundle:
        for item in bundle.infolist():
            name = Path(item.filename)
            if name.suffix != ".py" or name.is_absolute() or ".." in name.parts:
                continue
            file = root / name
            file.parent.mkdir(exist_ok=True, parents=True)
            raw = bundle.read(item)
            if file.exists():
                if file.read_bytes() != raw:
                    raise ValueError("Existing source snapshot differs")
            else:
                with file.open("xb") as f:
                    f.write(raw)
            pins[name.as_posix()] = hashlib.sha256(raw).hexdigest()

    def pin(p):
        return hashlib.sha256(Path(p).read_bytes()).hexdigest()

    cfg = {
        "commit": rev,
        "code": pins,
        "packetPin": pin("TOMPATHY_0.3_ENGINE_ONE_DAY_PACKET_2026-11-28.md"),
        "card": card,
        "protocolPin": pin(f"docs/exchange/result-sheets/{protocol(card)}.md"),
        "cutoffUnix": 1795968000,
    }
    prior = PREVIOUS[card]
    if prior:
        cfg["predecessorPlan"] = pin(day / (prior + "-plan.json"))
    if card.endswith("-late"):
        from day_held_recovery import registrations

        cfg.update(registrations(day, card.removesuffix("-late")))
        if card == "TP84-mark-rosters-late":
            from day_resource_transition import resource_stop

            proof = resource_stop(day, prior, cfg["predecessorPlan"])
            if proof is None:
                raise ValueError("TP82 lacks a verified resource stop")
            cfg["releasedPredecessor"] = proof
    if card == "TP88-discrimination-resume":
        from day_need_rotation_resume import register

        cfg.update(register(day))
    if card == "TP82-marks-resume":
        from day_held_recovery import registrations

        cfg.update(registrations(day, "TP82-marks"))
    if card == "TP88-bw":
        cfg["verifiedWBinding"] = pin(day / "G16-verification/binding.json")
        cfg["verifiedWCoverage"] = pin(
            "engine/validation/readers-g16-need-coverage-2026-11.json"
        )
    if card in RECOVERY:
        from day_held_recovery import registrations

        cfg.update(registrations(day, RECOVERY[card]))
    if card == "TP80-confirm":
        from day_topic_resume import preservation

        cfg.update(preservation(day))
    if card == "TP87-channel-inputs-confirm":
        path = day / "TP87-channel-inputs-a"
        names = {f"shards-{i:05d}.npz" for i in range(0, 4800, 100)}
        names.update(
            (
                "progress.json",
                "failed.json",
                "owner.json",
                "released.json",
                "exit-verification.json",
            )
        )

        def grab(name):
            return json.loads((path / name).read_bytes())

        proof = grab("exit-verification.json")
        if (
            {p.name for p in path.iterdir()} != names
            or not all(
                proof.get(k) is True
                for k in (
                    "nativeExited",
                    "releaseMatches",
                    "localLeaseAbsent",
                    "sharedLeaseAbsent",
                )
            )
            or "Resource gate" not in grab("failed.json")["reason"]
            or grab("progress.json")["verifiedShards"] != 4800
            or pin(path / "shards-04700.npz") != grab("progress.json")["latestPin"]
        ):
            raise ValueError("Different released channel intake or saved prefix")
        cfg["originalPlan"] = pin(day / "TP87-channel-inputs-plan.json")
        cfg["preserved"] = {n: pin(path / n) for n in sorted(names)}
    if card == "TP88-agreement-confirm":
        old = day / "TP88-agreement-a"
        if {p.name for p in old.iterdir()} != {"STOP"} or not (
            day / "TP88-agreement-admission/stopped.json"
        ).is_file():
            raise ValueError(
                "Original agreement observer has not stood down before admission"
            )
        cfg["supersededObserverPlan"] = pin(day / "TP88-agreement-plan.json")
    if card == "TP85-blog-confirm":
        stopped = day / "TP85-blog-a"
        proof = json.loads((stopped / "exit-verification.json").read_bytes())
        names = ("failed.json", "owner.json", "released.json", "exit-verification.json")
        if {p.name for p in stopped.iterdir()} != set(names) or not all(
            proof.get(k) is True
            for k in (
                "nativeExited",
                "releaseMatches",
                "sharedLeaseAbsent",
                "localLeaseAbsent",
            )
        ):
            raise ValueError(
                "Preserve prior blog inputs and results before a continuation"
            )
        if (
            "Resource gate"
            not in json.loads((stopped / "failed.json").read_bytes())["reason"]
        ):
            raise ValueError("Expected the recorded headroom stop")
        cfg["originalPlan"] = pin(day / "TP85-blog-plan.json")
        cfg["preserved"] = {name: pin(stopped / name) for name in names}
    if card == "TP86-inputs-b":
        stopped = day / "TP86-inputs-a"
        proof = json.loads((stopped / "exit-verification.json").read_bytes())
        if not all(
            proof.get(k) is True
            for k in (
                "nativeExited",
                "releaseMatches",
                "sharedLeaseAbsent",
                "localLeaseAbsent",
            )
        ):
            raise ValueError("Missing original intake release")
        if list(stopped.glob("*-raw.npz")) or (stopped / "receipt.json").exists():
            raise ValueError("Preserve completed intake work")
        cfg["firstAttempt"] = {
            k: pin(stopped / k)
            for k in (
                "failed.json",
                "owner.json",
                "released.json",
                "exit-verification.json",
            )
        }
    if card == "TP81-family-confirm":
        stopped = day / "TP81-family-a"
        if (stopped / "complete.json").exists() or (stopped / "counts-b.json").exists():
            raise ValueError("Completed count work must be preserved")
        cfg["preserved"] = {
            name: pin(stopped / name)
            for name in (
                "counts-a.json",
                "build-a.json",
                "input.json",
                "failed.json",
                "owner.json",
                "released.json",
                "exit-verification.json",
            )
        }
    if card == "TP86-confirm":
        stopped = day / "TP86-a"
        proof = json.loads((stopped / "exit-verification.json").read_bytes())
        if (
            not all(
                proof.get(k) is True
                for k in (
                    "nativeExited",
                    "releaseMatches",
                    "sharedLeaseAbsent",
                    "localLeaseAbsent",
                )
            )
            or (stopped / "complete.json").exists()
            or (stopped / "build-b.json").exists()
        ):
            raise ValueError("Expected a released partial analysis")
        cfg["originalPlan"] = pin(day / "TP86-plan.json")
        cfg["preserved"] = {
            k: pin(stopped / k)
            for k in (
                "input.json",
                "owner.json",
                "released.json",
                "exit-verification.json",
                "failed.json",
                "panel-a-ed.json",
                "panel-a-envent.json.tmp",
            )
        }
    if card in ("TP86-independent", "TP86-check"):
        if card == "TP86-check":
            unused = day / "TP86-independent-a"
            if {p.name for p in unused.iterdir()} != {"STOP"}:
                raise ValueError("The superseded observer admitted a worker")
            cfg["supersededObserverPlan"] = pin(day / "TP86-independent-plan.json")
        stopped = day / "TP86-confirm-a"
        proof = json.loads((stopped / "exit-verification.json").read_bytes())
        if (
            not all(
                proof.get(k) is True
                for k in (
                    "nativeExited",
                    "releaseMatches",
                    "sharedLeaseAbsent",
                    "localLeaseAbsent",
                )
            )
            or list(stopped.glob("panel-b-*"))
            or (stopped / "complete.json").exists()
            or "Resource gate"
            not in json.loads((stopped / "failed.json").read_bytes())["reason"]
        ):
            raise ValueError(
                "Expected a released resource stop with no completed B panels"
            )
        cfg["priorPlan"] = pin(day / "TP86-confirm-plan.json")
        cfg["preserved"] = {
            k: pin(stopped / k)
            for k in (
                "build-a.json",
                "panel-a-ed.json",
                "panel-a-envent.json",
                "input.json",
                "failed.json",
                "exit-verification.json",
                "owner.json",
                "released.json",
            )
        }
    dst.write_text(
        json.dumps(cfg, sort_keys=True) + "\n", encoding="utf8", newline="\n"
    )
    print(rev, pin(dst))


if __name__ == "__main__":
    main()
