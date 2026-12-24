"""Blind joins and full waveform integrity. No annotation or transcript content used as a predictor."""
import hashlib
import io
import json
import os
import re
import time
import zipfile
from collections import Counter,defaultdict
from pathlib import Path

import numpy as np
from scipy.io import wavfile
import word_table_lane as lane

HOST = "W"
NEEDS = ()
INDEX = "fb3d5df4fb7e24f87b7c895511131795b2ba320276644013fbc977a0164f84da"
SPEECH = "5d208e01632cc3e5242106fa2af3273e6dc5239fb8143131979ac74c4aa40657"

def digest(b):
    return hashlib.sha256(b).hexdigest()

def read_file(base,rec):
    path=Path(rec["path"])
    if path.is_absolute() or path.parts[0]!='open' or '..' in path.parts:
        raise ValueError("Not an open input")
    b=(base/path).read_bytes()
    if len(b)!=rec["bytes"] or digest(b)!=rec["sha256"]:
        raise ValueError("Source pin changed")
    return b

def decode(b):
    rate,x=wavfile.read(io.BytesIO(b))
    fmt=x.dtype.name
    if x.ndim==2:
        if x.shape[1]!=2 or not np.array_equal(x[:,0],x[:,1]):
            raise ValueError("distinct channels")
        x=x[:,0]
        fmt+="-duplicate"
    if x.ndim!=1 or not len(x) or rate<8000:
        raise ValueError("empty or invalid rate")
    if x.dtype==np.int16:
        x=x.astype(np.float32)/32768.
    elif x.dtype!=np.float32:
        raise ValueError("unsupported encoding")
    if not np.isfinite(x).all():
        raise ValueError("nonfinite")
    return rate,x,fmt

def validate(b):
    try:
        rate,x,fmt=decode(b)
        return rate,len(x),fmt
    except (ValueError,EOFError) as e:
        return 0,0,str(e) if str(e) in ("distinct channels","unsupported encoding","nonfinite") else "malformed"

def check_sides(base,root,check):
    path=root.parents[1]/"r44/dec22a/speech-index.json"
    assert lane.pin(path)==INDEX
    rows=lane.read(path)
    assert len(rows)==1652 and len({r['key'] for r in rows})==1652
    work=root/"speech"
    work.mkdir(exist_ok=True)
    # First-person sides first. Verify the historical manifest for every decoded stream.
    rows.sort(key=lambda r:not r["first"])
    seen={}
    folds={}
    speakers=set()
    for i,r in enumerate(rows):
        if i%8==0:
            check()
            lane.write(work/"progress.json",dict(checked=i,total=len(rows)))
        key=r["key"]
        v,s,p=re.fullmatch(r"V(\d+)_S(\d+)_I\d+_P(\w+)",key).groups()
        assert folds.setdefault((v,p),r["fold"])==r["fold"]
        assert folds.setdefault((v,s,"session"),r["fold"])==r["fold"]
        f=work/f"{i:05d}.json"
        files=r["files"]
        if f.exists():
            d=lane.read(f)
            assert d['index']==INDEX and d['audioPin']==files["audio"]["sha256"] and d['key']==key
        else:
            t=time.perf_counter()
            rate,n,fmt=validate(read_file(base,files["audio"]))
            d=dict(index=INDEX,key=key,audioPin=files["audio"]["sha256"],rate=rate,n=n,fmt=fmt)
            for k in ("1P-IS","3P-IS"):
                if k not in files:continue
                spans=[json.loads(x) for x in read_file(base,files[k]).splitlines() if x.strip()]
                d[k]=sum(0<=float(x["start_ts"])<float(x["end_ts"])<=n/max(rate,1)+0.05 and bool(x["annotation"]) for x in spans)
            d["seconds"]=time.perf_counter()-t
            lane.write(f,d)
        seen[key]=d
        if d.get("1P-IS"):
            speakers.add((v,p))
    first=[r for r in rows if seen[r["key"]].get("1P-IS")]
    groups=defaultdict(set)
    for r in first:
        v,s=re.match(r"V(\d+)_S(\d+)",r["key"]).groups()
        groups[(v,s)].add((v,r["key"].rsplit("_P",1)[1]))
    from r44_workstation import components
    # Connect through *all* recurring speakers, including unlabelled partners.
    import csv
    listing = base/"open/seamless-interaction-tables/raw/assets/filelist.csv"
    assert lane.pin(listing)=="e8ecdfd690286502193489b638208b70d1834dc3e25e2145050618e14dd568dc"
    all_people=defaultdict(set)
    with listing.open(encoding="utf-8-sig") as f:
        reader=csv.reader(f)
        pos=next(reader).index("file_id")
        for line in reader:
            v,s,p=re.fullmatch(r"V(\d+)_S(\d+)_I\d+_P(\w+)",line[pos]).groups()
            all_people[v,s].add((v,p))
    keys=components(all_people)
    joint={}
    for k in groups:
        assert joint.setdefault(keys[k],folds[(*k,"session")])==folds[(*k,"session")]
    load=Counter(r['fold'] for r in first)
    assert len(load)==5 and min(load.values())>=11
    lane.write(work/"progress.json",dict(checked=len(seen),total=len(rows)))
    return dict(sides=len(rows),first=len(first),third=sum(bool(x.get("3P-IS")) for x in seen.values()),
        speakers=len(speakers),components=len(joint),folds=[load[k] for k in range(5)],
        firstSegments=sum(x.get("1P-IS",0) for x in seen.values()),formats=dict(Counter(x['fmt'] for x in seen.values())),
        index=INDEX,receipt=digest(json.dumps(seen,sort_keys=True).encode()),medianReadSeconds=float(np.median([d["seconds"] for d in seen.values()])))

def run(w,root,check):
    base=Path(os.environ["SOUNDING_LINE_DATA_ROOT"])
    result=check_sides(base,root,check)
    p=base/"open/ravdess-audio-validation/raw/Audio_Speech_Actors_01-24.zip"
    assert lane.pin(p)==SPEECH
    formats=Counter()
    actors=set()
    with zipfile.ZipFile(p) as z:
        for i,k in enumerate(s for s in z.namelist() if s.lower().endswith(".wav") and not Path(s).name.startswith("._")):
            if i%50==0:check()
            rate,n,typ=validate(z.read(k))
            formats[typ]+=1
            if n: actors.add(Path(k).stem.split("-")[-1])
    p=base/"open/hilton-moser-vocalizations/raw/IDS-corpus-raw.zip"
    with zipfile.ZipFile(p) as z:
        sides=defaultdict(set)
        for k in z.namelist():
            f=Path(k)
            if not f.name.startswith(".") and f.suffix.lower()==".wav" and f.stem[-1] in "BD":
                sides[f.stem[:-1]].add(f.stem[-1])
        paired=sum(len(v)==2 for v in sides.values())
    return dict(seamless=result,ravdess=dict(pin=SPEECH,formats=dict(formats),actors=len(actors)),hiltonPairs=paired,eligible=result["first"]>=350)
