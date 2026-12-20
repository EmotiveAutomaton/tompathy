"""Audit private follow-up shards where they were produced. Only counts and pins travel."""

from collections import defaultdict

import numpy as np
import word_table_lane as lane
from w39_dec19c import (
    CARRY,
    CLOUDS,
    CPU_VIEWS,
    GAP,
    OMISSIONS,
    RATE,
    ROTATIONS,
    TIES,
    TRANSPORT,
    TURN_TRANSFER,
    digest,
)


def shard(path, key=None):
    data = lane.read(path)
    assert key is None or digest(key) == data["key"]
    assert digest(data["value"]) == data["pin"]
    return data["value"]


def rollup(rows, groups):
    assert len(groups) == len(rows)
    for row in rows:
        key = tuple(row[:3])
        assert row[3] == len(groups[key])
        np.testing.assert_allclose(
            row[4:], np.mean(groups.pop(key), axis=0), atol=1e-10, rtol=1e-10
        )
    assert not groups


def check_grid(path, z):
    from w39_dec19c_data import SOURCES
    from w39_dec19c_geometry import cases_for

    assert not z["outerRead"] and z["blind"]
    index = path / "index.json"
    assert lane.pin(index) == z["index"]
    items = lane.read(index)
    expected = {
        f"{src}-{method}-{k}-{f}-{s}": (src, k, method)
        for k, f, s, method in cases_for(path.name)
        for src in SOURCES
    }
    assert len(items) == z["fits"] == len(expected)
    groups = defaultdict(list)
    for tag, pin in items:
        key = expected.pop(tag)
        record = shard(path / f"{tag}.json")
        blob = path / f"{tag}.npz"
        assert (
            blob.stat().st_size == record["bytes"]
            and lane.pin(blob) == record["pin"] == pin
        )
        m = record["metrics"]
        assert len(m["matched"]) == key[1]
        groups[key].append(
            [
                m["explained"],
                float(np.median(m["matched"])),
                m["dead"],
                record["seconds"],
            ]
        )
    rollup(z["rows"], groups)
    assert len(z["bench"]) == 3
    for i, val in enumerate(z["bench"]):
        assert shard(path / f"bench-{i}.json", [path.name, i]) == val
        assert lane.pin(path / f"bench-{i}.npz") == val[1]
    return {"index": z["index"], "fits": len(items), "pilots": 3}


def check_transport(path, z, code):
    from w39_dec19c_data import SOURCES
    from w39_dec19c_geometry import cases_for
    from w39_dec19c_transport import parents

    units = [j for _, j in parents(path.name)]
    guard = digest(
        [code, path.name, [lane.pin(path.parent / j / "index.json") for j in units]]
    )
    index = path / "index.json"
    assert not z["outerRead"] and lane.pin(index) == z["index"]
    items = lane.read(index)
    expected = {
        f"{method}-{k}-{f}-{s}": (k, method)
        for j in units
        for k, f, s, method in cases_for(j)
    }
    assert len(items) == z["pairs"] == len(expected) == 1125
    groups = defaultdict(list)
    for tag, pin in items:
        k, method = expected.pop(tag)
        p = path / f"{tag}.json"
        assert lane.pin(p) == pin
        for src, row in zip(SOURCES, shard(p, [guard, tag]), strict=True):
            assert len(row) == 7 and np.isfinite(row).all()
            np.testing.assert_allclose(
                row[3:5], np.array(row[1:3]) - row[0], atol=1e-10
            )
            groups[src, k, method].append(row)
    rollup(z["rows"], groups)
    assert len(z["pilotPins"]) == len(z["pilot"]) == 3
    for i, h in enumerate(z["pilotPins"]):
        p = path / f"pilot-{i}.json"
        assert lane.pin(p) == h and len(shard(p, [guard, "pilot", i])) == 7
    return {"index": z["index"], "pairs": len(items), "pilots": 3}


def check_history(path, z, code):
    from w39_dec19c_editor import PIN

    assert lane.pin(path.parent / "TP229-click/oof.npz") == z["parent"] == PIN
    bind = digest([code, PIN, lane.pin(path.parent / "TP215-bind/menus.jsonl")])
    assert set(z["forecastPins"]) == {"1", "4", "8", "all"}
    size = z["displays"]
    seen = []
    for label, pin in z["forecastPins"].items():
        p = path / f"prob-{label}.npz"
        assert lane.pin(p) == pin
        with np.load(p, allow_pickle=False) as arrays:
            for key in ("own", "donor"):
                values = arrays[key]
                assert (
                    values.shape == (size, 6)
                    and np.isfinite(values).all()
                    and (values > 0).all()
                )
                np.testing.assert_allclose(values.sum(axis=1), 1)
            for key in ("matched", "eligible"):
                assert arrays[key].dtype == bool and arrays[key].shape == (size,)
            assert (arrays["eligible"] | ~arrays["matched"]).all()
            for arm, mask in (("history", "eligible"), ("matched donor", "matched")):
                rows = [r for r in z["rows"] if r[:3] == [label, "all", arm]]
                assert rows and rows[0][4] == int(arrays[mask].sum())
        for pos in range(z["sessions"]):
            p = path / f"{label}-{pos}.json"
            own, donor = shard(p, [bind, label, pos])
            assert not donor or len(own) == len(donor)
            assert all(0 <= i < size for i in own + donor)
            seen.append(lane.pin(p))
    return {
        "displays": size,
        "sessions": z["sessions"],
        "shards": len(seen),
        "forecasts": z["forecastPins"],
        "cache": digest(seen),
    }


def spark_check(remote, k, pin, code):
    from w39_register import REMOTE

    assert k in OMISSIONS or k in TIES or k in TURN_TRANSFER
    return remote(f"""
import json,hashlib,math
from pathlib import Path
p=Path({REMOTE!r})/'cards'/{k!r}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def h(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
assert sha(p/'result.json')=={pin!r}
z=json.loads((p/'result.json').read_bytes())
assert z['parent']==sha(p.parent/'TP228-votes/weights.npz')
assert set(z['diagnostics'])=={{'draw','pooled'}}
checked=[]
for kind in ('draw','pooled'):
 stamp=[p.name,{code!r},z['parent'],kind]
 def verify(i):
  path=p/f'{{kind}}-{{i}}.json'
  r=json.loads(path.read_bytes())
  assert r['key']==h(stamp+[i]) and r['pin']==h(r['value'])
  checked.append(sha(path))
  return r['value']
 meta=z['diagnostics'][kind]
 rival=verify('rival')
 assert checked[-1]==meta['rivalPin'] and [rival['lambda'],rival['scale'],rival['seconds']]==[meta['penalty'],meta['scale'],meta['reducedSeconds']]
 records=[verify(i) for i in (-3,-2,-1,-4,*range(200))]
 assert h(checked[-204:])==meta['shardsPin']
 assert len(meta['pilots'])==3 and all(a>=b['seconds']>0 for a,b in zip(meta['pilots'],records[:3]))
 rows=[r for r in z['rows'] if r[0]==kind]
 assert len(rows)==len(records[3]['gains']) and sum(r[1]=='all' for r in rows)==1
 for row in rows:
  assert row[2:9]==records[3]['gains'][row[1]]
  if row[1]=='all':
   assert len(rival['logits'])==row[2] and all(math.isfinite(x) for x in rival['logits'])
   assert row[9]==sum(r['gains']['all'][-3]>=.005 and r['gains']['all'][-2]>0 for r in records[4:])
  else:assert row[9] is None
assert len(checked)==410
print(json.dumps(dict(shards=len(checked),orderedDigest=h(checked),aggregate={pin!r})))
""")


def gap_check(remote, pin, code):
    from w39_register import REMOTE

    return remote(f"""
import json, hashlib, math
from pathlib import Path
p = Path({REMOTE!r}) / 'cards' / {GAP!r}
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def h(obj): return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
assert sha(p / 'result.json') == {pin!r}
z = json.loads((p / 'result.json').read_bytes())
assert z['parent'] == sha(p.parent / 'TP228-completion/result.json')
rows = []
for kind in ('draw','pooled'):
    file = p / (kind + '.json')
    assert sha(file) == z['panels'][kind]
    part = json.loads(file.read_bytes())
    assert part['key'] == h([p.name, {code!r}, z['parent'], kind])
    assert part['pin'] == h(part['value'])
    cells = dict((r[0], r) for r in part['value'])
    assert 'all' in cells and len(cells) == len(part['value'])
    assert ('equal mix' in cells) == ('match' in cells and 'opposite' in cells)
    for r in part['value']:
        assert len(r) == 10 and min(r[3:5]) >= 11 and r[1] >= r[3] and r[2] >= r[4]
        assert math.isclose(r[5]-r[6], r[7], abs_tol=1e-12)
        assert r[8:] == [None,None] or r[8] <= r[9]
        rows.append([kind, *r])
    if 'equal mix' in cells:
        for i in (5,6,7):
            assert math.isclose(cells['equal mix'][i], (cells['match'][i]+cells['opposite'][i])/2, abs_tol=1e-12)
assert rows == z['rows']
print(json.dumps(dict(shards=2,aggregate={pin!r},rows=len(rows))))
""")


def full_check(remote, pin, code):
    from w39_dec19c_full import CLOCKS, DONE, FLAT
    from w39_register import REMOTE

    return remote(f"""
import json, hashlib
from pathlib import Path
w = Path({REMOTE!r})
p = w / 'cards/TP233-full'
def sha(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def h(obj): return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
assert sha(p / 'result.json') == {pin!r}
z = json.loads((p / 'result.json').read_bytes())
assert z['receipt'] == {DONE!r} == sha(w / 'jobs/Q85/done.json')
assert sha(w / 'jobs/Q85/hs/rows.jsonl') == {FLAT!r}
assert z['panel'] == sha(w / 'cards/TP233-opening/panel.npz')
c=z['coverage']
assert z['anchor'] == h([{code!r},z['receipt'],{FLAT!r},z['panel'],c])
assert c['originalWriters']==852 and c['originalOpenings']==138829
assert c['dependent union']['writers']==852+c['newWriters']
assert c['dependent union']['slots']==304346-c['offCalendar']+c['unscoredSlots']
rows=[]
i=0
for label in ['additional writers','dependent union']:
    stats=c[label]
    n,k=stats['opportunityAndReturns']
    assert 0 <= k <= n <= stats['slots'] and stats['usable'] <= stats['marked']
    for lag,days in {CLOCKS!r}:
        file=p/(str(i)+'.json')
        assert sha(file)==z['shards'][i]
        data=json.loads(file.read_bytes())
        assert data['key']==h([z['anchor'],label,lag,days]) and data['pin']==h(data['value'])
        for r,outcome in zip(data['value'],['above training mean','level'],strict=True):
            assert len(r)==12 and r[:3]==[outcome,lag,days] and r[3]>=r[4]
            assert r[5:]==[None]*7 or (r[4]>=11 and r[6] in (2,8,32,128) and r[10]<=r[11])
            rows.append([label,stats['writers'],stats['marked'],stats['usable'],n,k,*r])
        i+=1
assert z['rows']==rows and i==len(z['shards'])==14
print(json.dumps(dict(shards=i,aggregate={pin!r},rows=len(rows))))
""")


def length_check(remote, pin, code):
    from w39_register import REMOTE

    return remote(f"""
import json,hashlib
from pathlib import Path
p=Path({REMOTE!r})/'cards/TP228-length-balance'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def h(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
assert sha(p/'result.json')=={pin!r}
z=json.loads((p/'result.json').read_bytes())
assert z['parent']==sha(p.parent/'TP228-finish-gap/result.json')
assert z['anchor']==h([{code!r},p.name,z['parent']])
rows=[]
for label,counts in [('draw',[3248,798]),('pooled',[1248,324])]:
    path=p/(label+'.json')
    item=json.loads(path.read_bytes())
    assert sha(path)==z['files'][label] and item['key']==h([z['anchor'],label])
    assert h(item['value'])==item['pin']
    cells={{r[0]:r for r in item['value']}}
    assert cells['observed'][1:3]==counts
    for r in item['value']:
        assert len(r)==12 and min(r[3:5])>=11 and all(0<=x<=1 for x in r[5:7])
        assert abs(r[7]-r[8]-r[9])<1e-10 and (r[10:] == [None,None] or r[10]<=r[11])
        rows.append([label,*r])
    if 'equal bands' in cells:
        bands=[cells[k] for k in ('finished shorter','similar','finished longer')]
        for i in (1,2): assert sum(r[i] for r in bands)==counts[i-1]
        for i in range(5,10): assert abs(cells['equal bands'][i]-sum(r[i] for r in bands)/3)<1e-10
assert rows==z['rows']
print(json.dumps(dict(aggregate={pin!r},shards=2,rows=len(rows))))
""")


def support_check(remote, pin, code):
    from w39_register import REMOTE

    return remote(f"""
import json,hashlib
from pathlib import Path
p=Path({REMOTE!r})/'cards/TP233-support'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def h(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
assert sha(p/'result.json')=={pin!r}
z=json.loads((p/'result.json').read_bytes())
f=p.parent/'TP233-full/result.json'
assert z['parent']==sha(f)
assert z['anchor']==h([{code!r},p.name,z['parent']])
rows=[]
for label in ('additional writers','dependent union'):
    (ref,)=[r for r in json.loads(f.read_bytes())['rows'] if r[0]==label and r[6:9]==['above training mean',1,7]]
    key=label.split()[0]
    path=p/(key+'.json')
    item=json.loads(path.read_bytes())
    assert sha(path)==z['files'][key] and item['key']==h([z['anchor'],key])
    sub=item['value']
    assert h(sub)==item['pin'] and [r[1] for r in sub]==['none','1 to 9','10 or more']
    assert [sum(r[i] for r in sub) for i in (2,3)]==ref[9:11]
    assert sub[0][4]==0 and sub[0][7] in (None,0)
    for r in sub:
        assert len(r)==10 and r[0]==label and 0<=r[4]<=r[2] and 0<=r[3]<=r[2]
        if r[3]<11: assert r[5:]==[None]*5
        else: assert r[8]<=r[9] and min(r[5:7])>=0
    if all(r[3]==0 or r[3]>=11 for r in sub):
        for n,m,i in ((2,5,13),(2,6,14),(3,7,15)):
            assert abs(sum(r[n]*(r[m] or 0) for r in sub)/ref[9+n-2]-ref[i])<1e-10
    rows.extend(sub)
assert rows==z['rows'] and len(z['files'])==2
print(json.dumps(dict(aggregate={pin!r},shards=2,rows=len(rows))))
""")


def audit(w, n, report, inventory, remote):
    result = {}
    for k, item in report["results"].items():
        z = item["value"]
        path = w / "cards" / k
        if k == "TP233-support":
            details = support_check(
                remote, item["pin"], inventory["scripts/w39_dec19c_support.py"]
            )
        elif k == "TP229-session":
            from w39_dec19c_support import audit as check_session

            details = check_session(path, z, inventory["scripts/w39_dec19c_support.py"])
        elif k == "TP228-length-balance":
            details = length_check(
                remote, item["pin"], inventory["scripts/w39_dec19c_sunday.py"]
            )
        elif k == "TP229-weight":
            from w39_dec19c_sunday import audit as check_weight

            details = check_weight(path, z, inventory["scripts/w39_dec19c_sunday.py"])
        elif k == "TP233-full":
            details = full_check(
                remote, item["pin"], inventory["scripts/w39_dec19c_full.py"]
            )
        elif k == "TP229-recency":
            from w39_dec19c_recency import audit as check_recency

            details = check_recency(path, z, inventory["scripts/w39_dec19c_recency.py"])
        elif k == GAP:
            details = gap_check(
                remote, item["pin"], inventory["scripts/w39_dec19c_gap.py"]
            )
        elif k in RATE + CLOUDS:
            from w39_dec19c_blind import audit as blind_audit

            details = blind_audit(path, z, inventory["scripts/w39_dec19c_blind.py"])
        elif k in TIES or k in TURN_TRANSFER:
            details = spark_check(
                remote, k, item["pin"], inventory["scripts/w39_dec19c_ties.py"]
            )
        elif k in OMISSIONS:
            details = spark_check(
                remote, k, item["pin"], inventory["scripts/w39_dec19c_omission.py"]
            )
        elif k == "TP229-history":
            details = check_history(path, z, inventory["scripts/w39_dec19c_history.py"])
        elif k == "TP229-propensity":
            from w39_dec19c_propensity import audit as check_propensity

            details = check_propensity(
                path, z, inventory["scripts/w39_dec19c_propensity.py"]
            )
        elif k in CARRY:
            from w39_dec19c_carry import audit as check_carry

            details = check_carry(path, z, inventory["scripts/w39_dec19c_carry.py"])
        elif k in ROTATIONS:
            from w39_dec19c_orientation import audit as check_rotations

            details = check_rotations(
                path, z, inventory["scripts/w39_dec19c_orientation.py"]
            )
        elif k in TRANSPORT:
            details = check_transport(
                path, z, inventory["scripts/w39_dec19c_transport.py"]
            )
        elif k == "TP225-shapes-wide" or k in CPU_VIEWS:
            details = check_grid(path, z)
        else:
            raise ValueError(k)
        result[k] = {"source": item["pin"], "checked": details}
    return {"block": n, "released": report["exit"]["at"], "results": result}
