"""TP171. Exchange only the chat training control in each source-bound transfer design."""

import os
import sys
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week42_parent_pairs import signed
from w39_week42_q83_pairs import paired_source
from w39_week42_second import paired_controls

LOCAL = "TP171-chat-event-keys"
PARENTS = {
    "TP163-TP100-events": "24409b016355732cbfc1ca978bdfa40d712744c7c0b9ca5575e4e3b68ac8805c",
    "TP163-TP100-stories": "5210123b8b270d28a8b9e511bb8387559e26cc1e95bc888290e1a9d8db23578a",
    "TP163-TP114-b-events": "3a4bed4bc01978548632e4feb255d7999461e24794f47ab15e80e991b59fe637",
    "TP163-TP114-b-stories": "5a6460f9629836fba35976328121725012a70eddd1ace9193c92ba6d1c86ede6",
}


def replace_plain(keys, original, replacement):
    if not np.isfinite(replacement).all():
        raise ValueError("Incomplete second chat panel")
    for k in keys.values():
        if not np.array_equal(k["plain"][:, 1], original):
            raise ValueError("Changed original chat covariate")
        k["plain"] = np.column_stack((k["plain"][:, 0], replacement))


def change_chat(week, train, reader, pins):
    ids, first, second, sources = paired_source(week, "G55")
    design = np.load(week / "copies/carry/ed-ids.npy", allow_pickle=False)
    order = {key: i for i, key in enumerate(ids)}
    if len(ids) != len(design) or set(ids) != set(design):
        raise ValueError("Unmatched chat panels")
    ix = [order[key] for key in design]
    controls, agreement, reliability = paired_controls(
        first[ix], second[ix], train["writer"]
    )
    replace_plain(train["keys"], signed(first[ix]), controls[reader])
    pins["chatControl"] = {
        "reader": reader,
        "sources": sources,
        "agreement": agreement,
        "reliability": reliability,
    }


def run(week, unit, check):
    from w39_week42_key_adjustment import fit
    from w39_week42_masked_keys import channel_call
    from w39_week42_masked_keys import run as masked

    panels, refs, decisions = {}, {}, {}
    for parent, pin in PARENTS.items():
        if (parent == "TP163-TP100-events") != (unit == LOCAL):
            continue
        source = week / "cards" / parent / "result.json"
        require_pin(source, pin)
        old = lane.read(source)
        refs[parent] = pin
        mask = "TP114" in parent
        for reader in ("B", "mean"):
            check()
            key = parent + "-" + reader
            folder = week / "cards" / unit / key
            folder.mkdir(exist_ok=True)
            data = (masked if mask else fit)(
                week, parent, check, chat_reader=reader, dest=folder
            )
            control = data["pins"].pop("chatControl")
            if (
                data["pins"] != old["pins"]
                or data["counts"] != old["counts"]
                or data["tables"].keys() != old["tables"].keys()
            ):
                raise ValueError("TP171 changed a non-chat binding")
            cells = {}
            for name, row in data["tables"].items():
                former = old["tables"][name]
                if "result" not in former:
                    if "result" in row:
                        raise ValueError("An excluded comparison entered the panel")
                    cells[name] = {"call": row["call"], "word": "unavailable"}
                    continue
                z, previous = row["result"], former["result"]
                if any(
                    z[k] != previous[k]
                    for k in ("n_fit", "n_new", "n_clusters_new", "B")
                ):
                    raise ValueError(
                        "Original transfer population or resampling changed"
                    )
                cell = cells[name] = {
                    "result": z,
                    "firstDifference": previous["diff_SEV_ONE"],
                }
                if mask:
                    cell.update(call=row["call"], word=row["verdict"]["word"])
            panels[key] = {"control": control, "tables": cells}
            lane.write(
                week / "cards" / unit / "progress.json",
                {"completed": len(panels), "latest": key, "at": lane.now()},
            )
    if unit != LOCAL:
        for reader in ("B", "mean"):
            groups = {}
            for src in ("events", "stories"):
                for label, cell in panels[f"TP163-TP114-b-{src}-{reader}"][
                    "tables"
                ].items():
                    role, ch = label.split("/")
                    groups.setdefault(ch, []).append(
                        {
                            "reader": role,
                            "source": src,
                            "call": cell["call"],
                            "word": cell["word"],
                        }
                    )
            decisions[reader] = {k: channel_call(c) for k, c in groups.items()}
    return {
        "unit": unit,
        "parents": refs,
        "panels": panels,
        "maskedDecisions": decisions,
        "limit": "Only the chat comparator changes. Form C has no calibrated verdict. A sampled second story reader cannot stand in for a complete pass.",
    }


def measure(week, name, check):
    from w39_cpu import guarded_child

    out = week / "cards" / name / "operator-result.json"
    if not out.exists() and guarded_child(
        [sys.executable, "-B", str(Path(__file__).resolve()), str(week), name], check
    ):
        raise RuntimeError("Second-reader chat comparison stopped before its receipt")
    data = lane.read(out)
    if data["unit"] != name or len(data["panels"]) != (2 if name == LOCAL else 6):
        raise ValueError("Incomplete TP171 chat result")
    return data


if __name__ == "__main__":
    from w39_lock import check
    from w39_week42 import use_operators

    wk, name = Path(sys.argv[1]), sys.argv[2]
    use_operators(wk)
    lane.write(
        wk / "cards" / name / "operator-result.json",
        run(wk, name, lambda: check(wk, Path(os.environ["W39_BLOCK_DIR"]))),
    )
