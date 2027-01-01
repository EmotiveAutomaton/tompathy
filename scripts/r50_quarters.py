"""TP292-search, component one. Frame-weighted quarter pooling from signed bins, no network."""
from pathlib import Path
import hashlib
import os
import shutil

import numpy as np
import word_table_lane as lane
from r49_studio import ticks
from r49_waveproof import check_shapes
from r50_speech import ORDER, receipt


def batches(inventory, limit=4096):
    first = n = 0
    for i, (_, _, samples) in enumerate(inventory):
        if n and n + samples//4000 > limit:
            yield first, i, n
            first, n = i, 0
        n += samples//4000
    if first < len(inventory):
        yield first, len(inventory), n


def materialize(files, inventory, first, end, count, check):
    matrix = np.empty((count, 2*3072 + 22), dtype="f")
    used = 0
    for i in range(first, end):
        check()
        sig, pin, samples = inventory[i]
        path = files/f"{i:05}.npz"
        if lane.pin(path) != pin:
            raise ValueError("unverified quarter source")
        with np.load(path, allow_pickle=False) as record:
            size = check_shapes(record, samples, sig)
            if size == 0:
                continue
            a = record["acoustic"]
            lo, hi, _ = ticks(record["states"], record["support"], a)
            matrix[used:used+size,:3072] = lo
            matrix[used:used+size,3072:6144] = hi
            matrix[used:used+size,6144:] = a[:,:22]
            used += size
    if used != count or not np.isfinite(matrix).all():
        raise ValueError("quarter alignment")
    return matrix


def run(root, out, check):
    old = root.parents[1]/"r49/dec30a"
    assert lane.pin(old/"continuation.json")==lane.read(root/"STAGE1")["previous"]
    proof = lane.read(root/"results/TP292-bind.json")["result"]
    src = receipt(old, "TP287-extract")
    assert src["panels"] == proof["panels"] and src["n"] == proof["inputs"] == 23197
    assert src["resolution"]==125 and src["acoustic"]==250 and not src["causal"]
    folder = root/"quarters"
    folder.mkdir(exist_ok=True)
    signed = hashlib.sha256()
    chain = hashlib.sha256()
    summary = {}
    done = ticks_total = 0
    op = lane.pin(Path(__file__))
    for tag in ORDER:
        check()
        dest = folder/tag
        dest.mkdir(exist_ok=True)
        directory = old/"wave125"/tag
        index = directory/"index.json"
        expected = src["panels"][tag]
        assert lane.pin(index)==expected["index"]
        inventory = lane.read(index)
        assert len(inventory) == expected["rows"]
        entries = []
        total = 0
        for first, end, count in batches(inventory):
            check()
            path = dest/f"{first:05}.npy"
            note = path.with_suffix(".json")
            header = dict(first=first,end=end,count=count,operator=op,source=expected["index"])
            if not note.exists():
                if shutil.disk_usage(root).free < 21*2**30:
                    raise RuntimeError("insufficient private scratch")
                mat = materialize(directory, inventory, first, end, count, check)
                tmp = path.with_suffix(".new.npy")
                if not path.exists():
                    with tmp.open("wb") as stream:
                        np.save(stream,mat,allow_pickle=False)
                        stream.flush()
                        os.fsync(stream)
                    tmp.replace(path)
                with path.open("rb") as stream:
                    assert np.array_equal(np.load(stream,allow_pickle=False),mat)
                del mat
                lane.write(note,dict(**header,pin=lane.pin(path)))
            row = lane.read(note)
            assert row==dict(**header,pin=lane.pin(path))
            chain.update(bytes.fromhex(row["pin"]))
            for _, pin, _ in inventory[first:end]:
                signed.update(bytes.fromhex(pin))
            entries.append(row)
            total += count
            done += end-first
            ticks_total += count
            lane.write(out/"progress.json",dict(step="quarter pooling",panel=tag,files=done,
                                                done=ticks_total,total=proof["ticks"]))
        assert total==expected["ticks"]
        manifest = dest/"index.json"
        if not manifest.exists():
            lane.write(manifest,entries)
        assert lane.read(manifest)==entries
        summary[tag] = dict(ticks=total,files=len(inventory),parts=len(entries),index=lane.pin(manifest))
    assert done==23197 and ticks_total==2382706 and signed.hexdigest()==proof["proof"]["chain"]
    return dict(operator=op,quarters=ticks_total,recordings=done,panels=summary,chain=chain.hexdigest(),
                sourceChain=signed.hexdigest(),newExtractions=0,learned=False,causal=False)
