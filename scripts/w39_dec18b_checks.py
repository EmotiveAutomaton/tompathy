"""Dispatch preflight with generated inputs only."""

import tempfile
from pathlib import Path

import word_table_lane as lane
from w39_dec18b import DRAIN, FREEZE, authorize, cutoff, routes, verify_inputs
from w39_lock import Park


def refuses(fn, expected=ValueError):
    try:
        fn()
    except expected:
        return
    raise AssertionError("Unsafe acceptance")


def fixtures():
    from w39_dec18b_menu import fixtures as menu

    menu()
    assert callable(routes("TP215-bind"))
    refuses(lambda: routes("TP215-unknown"))
    cutoff(True, 20, FREEZE - 1)
    refuses(lambda: cutoff(True, 1, FREEZE), Park)
    refuses(lambda: cutoff(False, 0, DRAIN), Park)
    with tempfile.TemporaryDirectory() as td:
        w = Path(td)
        block = w / "week42/blocks/135/workstation_cpu"
        block.mkdir(parents=True)
        lane.write(block.parent / "armed.json", {"registeredCommit": "stale"})
        refuses(lambda: authorize(w, block, "TP215-bind"))
        partial = w / "result.partial"
        partial.write_bytes(b"broken")
        assert not (w / "result.json").exists()
        inputs = {str(partial): lane.pin(partial)}
        verify_inputs(inputs)
        partial.write_bytes(b"changed")
        refuses(lambda: verify_inputs(inputs))
        lock = w / "gpu.lock"
        with lane.lease(lock):

            def duplicate():
                with lane.lease(lock):
                    raise AssertionError("Duplicate GPU owner")

            refuses(duplicate, lane.Busy)
        with lane.lease(lock):
            pass
        import numpy as np
        from w39_dec18b_gpu import intact

        stem = w / "shard"
        dst = stem.with_suffix(".npy")
        with partial.open("wb") as f:
            np.save(f, np.arange(12), allow_pickle=False)
        assert not intact(stem, "first")
        partial.replace(dst)
        assert not intact(stem, "first")
        lane.write(stem.with_suffix(".json"), {"key": "first", "pin": lane.pin(dst)})
        assert intact(stem, "first")
        refuses(lambda: intact(stem, "changed"))
        dst.write_bytes(b"broken")
        refuses(lambda: intact(stem, "first"))
    print("Dispatch checks and 11 CoAuthor cases passed.")
