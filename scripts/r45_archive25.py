"""W-only checks on two archive projections. No profiles or cross-machine copies."""

import os
from pathlib import Path

import word_table_lane as lane

CMV = "conversations-gone-awry-cmv-corpus"
SOT = "sotopia-hard-episodes-v1"
CHECKSUMS = {
    CMV: (
        "2033d2a098482e44b8f7969861f07cfd6e4bf66ea67858d5ef76becbc962581a",
        "f6f47c8dc207e07a68d0be106d625d03a15732f14986aa2846e0625e642b2e2f",
        "98ecd9d24222f4a26cf1e6727d2a33b1883c1d89f72dad653cde6f08018ab0d6",
        "d89539986d28bfdb99f84f7359ed24ea81e3b7bbd5d66323225cc0d0769ca2ff",
    ),
    SOT: (
        "494606b95423203da7117efaa60dab3ced7b39dcdf0a423ecbec12a3ff762e6e",
        "9e55ea4d95ff8231acd1e67cf6f6b47b4b922189fcae59793d5f211048febd66",
        "f65999e1588e958a19d4b1f95ff6d1ad19762e8e303dfff501bc0b6de3d2f762",
        "58bd6128175ac25abea5fee60b36c6cd1cc1c4a2dc7e0f63267d7f4a56f818dd",
    ),
}


def projection(name, check):
    base = Path(os.environ["SOUNDING_LINE_DATA_ROOT"])
    assert os.name == "nt"
    folder = base / "open" / name
    handoff = base / "_handoffs/repo-requests/DC-20261225-TOMPATHY-R45-INTAKE"
    assert (
        lane.pin(handoff / "RETURN.md")
        == "403dd72d0f7e6c264a9879363ac24fb43ae93c3627f0fc832b5f09d7caf6f390"
    )
    for doc, sha in zip(
        ("READY", "MANIFEST", "SCHEMA", "CLOCK_CHECKS"), CHECKSUMS[name], strict=True
    ):
        check()
        assert lane.pin(folder / (doc + ".json")) == sha
    names = (
        {"opening_pairs.jsonl"}
        if name == CMV
        else {"hard_roles.json", "task_episode_join.jsonl", "hard_panel.jsonl"}
    )
    if name == SOT:
        assert (
            lane.pin(handoff / "ROLE_JOIN.md")
            == "a026e2f5df64c40ccb8b8abe80cac90185525c7bad307f603f2f9ab5bdf4917e"
        )
    for row in lane.read(folder / "MANIFEST.json")["files"]:
        check()
        path = base / row["path"]
        assert path.parent == folder / "raw"
        names.remove(path.name)
        assert path.stat().st_size == row["bytes"] and lane.pin(path) == row["sha256"]
    assert not names
    return folder / "raw"
