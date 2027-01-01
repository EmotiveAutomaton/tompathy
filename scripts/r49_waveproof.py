"""Verify the complete local temporal bank once under the next workstation lease."""
from pathlib import Path
import hashlib
import numpy as np


def check_filing(filed, result, proof):
    """Bind the whole bank to the extraction report before any partner scoring."""
    totals = filed["aggregate"]
    if (
        filed["unit"] != "TP287-extract"
        or filed["sourceReceiptPin"] != proof["receipt"]
        or totals["expectedChain"] != proof["chain"]
        or totals["recordings"] != proof["inputs"]
        or totals["panels"] != result["panels"]
        or totals["ticks"] != sum(p["ticks"] for p in result["panels"].values())
        or totals["model"] != result["weights"]
        or totals["operator"] != result["operator"]
    ):
        raise ValueError("extraction report does not match the verified wave bank")


def check_shapes(record, samples, signature):
    assert record["signature"].item() == signature and record["samples"].item() == samples
    cells, tail = divmod(samples, 4000)
    bins = (samples+1999)//2000
    assert samples > 0 and tail == record["tail"].item()
    state, support, acoustic = (record[k] for k in ("states","support","acoustic"))
    assert state.shape == (bins,13,768) and acoustic.shape == (cells,26)
    assert support.shape == (bins,) and (support >= 0).all()
    assert np.isfinite(state).all() and np.isfinite(acoustic).all()
    assert np.all(state[support == 0] == 0)
    assert np.all(acoustic[:,22:] == 0)
    # No feature may straddle a WavLM context reset at eight seconds.
    # Count the 400-sample windows whose centers land in each half-tick.
    # A correct total is insufficient when adjacent cells have been exchanged.
    for offset in range(0,samples,128000):
        size = min(samples-offset,128000)
        frames = max(0,1+(size-400)//320)
        edges = np.arange((size+1999)//2000+1)*2000
        counts = np.diff(np.searchsorted(200+320*np.arange(frames),edges))
        begin = offset//2000
        assert np.array_equal(support[begin:begin+len(counts)],counts)
    return cells


def verify(root, check):
    import word_table_lane as lane
    from r49_extract import ORDER
    from r49_units import prior
    unit = "TP287-extract"
    result = prior(root,unit)
    assert result["causal"] is False and result["acoustic"] == 250 and result["resolution"] == 125
    assert set(result["panels"]) == set(ORDER)
    path = root/"results"/(unit+".json")
    block = lane.read(path)["block"]
    v = lane.read(root/(block+"-verified.json"))
    assert v["nativeExited"] and v["ok"] and v["plan"]["identity"] == "r49/dec30a"
    assert v["released"]["native"] == lane.read(root/block/"owner.json")["native"]
    assert v["plan"]["scripts"]["r49_extract.py"] == result["operator"]
    assert v["results"][unit] == [lane.read(path),lane.pin(path)]
    chain = hashlib.sha256()
    total = 0
    output = Path(__file__).resolve().parent.parent
    for name,count in ORDER.items():
        survey = result["panels"][name]
        directory = root/"wave125"/name
        index = directory/"index.json"
        assert lane.pin(index) == survey["index"]
        items = lane.read(index)
        assert count == len(items) == survey["rows"]
        assert sum(1 for _ in directory.glob("*.npz")) == count
        cells = 0
        for i,(sig,pin,n) in enumerate(items):
            check()
            f = directory/f"{i:05}.npz"
            assert lane.pin(f) == pin
            with np.load(f,allow_pickle=False) as z:
                cells += check_shapes(z,n,sig)
            chain.update(bytes.fromhex(pin))
            total += 1
            if total % 100 == 0:
                lane.write(output/"progress.json",dict(step="verify wave bank",done=total,total=result["n"]))
        assert cells == survey["ticks"]
    assert total == result["n"] == sum(ORDER.values())
    proof = dict(inputs=total, chain=chain.hexdigest(), receipt=lane.pin(path))
    report = Path("docs/exchange/r49/dec30a/results/TP287-extract.json")
    check_filing(lane.read(report), result, proof)
    return proof
