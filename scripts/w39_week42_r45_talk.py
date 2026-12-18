"""TP208. Strict reply edges, called by the counted Spark CPU runner. No text leaves Spark."""
import hashlib
import zipfile
from collections import defaultdict
import numpy as np

TALK_BIND45='efc5a67ddb79343262d98592c4a391cbad85767c0b9aa7f9bdd82bdfc0c0f191'


def next45(index,person,parent,ts,rage,pleasure,reverse,check):
    # One strictly later message per writer. Simultaneous candidate messages are ambiguous.
    sign=-1 if reverse else 1
    clock=sign*ts
    order=np.argsort(clock,kind='stable')
    outgoing=defaultdict(list);incoming=defaultdict(list)
    for i in order:
        outgoing[person[i]].append(i)
        if parent[i]>=0 and person[parent[i]]!=person[i]:
            incoming[person[parent[i]]].append(i)
    threshold=np.nanquantile(pleasure,2/3)
    top={k:np.quantile(rage[z],.8) for k,z in outgoing.items()}
    from bisect import bisect_right
    def following(ii,key):
        j=bisect_right(ii,clock[key],key=clock.__getitem__)
        if j==len(ii) or clock[ii[j]]-clock[key]>604800:return None
        if j+1<len(ii) and clock[ii[j+1]]==clock[ii[j]]:return -1
        return ii[j]
    data=defaultdict(list);total=0;ties=0;missing=0
    for i in index:
        b=person[i]
        if rage[i]<top[b]:continue
        total+=1
        if total%1000==0:check()
        j=following(outgoing[b],i)
        if j is None:missing+=1;continue
        k=following(incoming[b],i)
        if j==-1 or k==-1 or (k is not None and clock[k]==clock[j]):
            ties+=1;continue
        cat='none'
        if k is not None and clock[k]<clock[j]:
            cat='same' if person[k]==person[parent[i]] else 'other'
            cat+=('-unread' if not np.isfinite(pleasure[k]) else '-pleasant' if pleasure[k]>=threshold else '-rest')
        data[cat].append((b,rage[i],rage[j],float(clock[j]-clock[i])/3600))
    cells=[];passed=True
    for cat in ['same-pleasant','other-pleasant','same-rest','other-rest','same-unread','other-unread','none']:
        z=data[cat];p=len({r[0] for r in z})
        cells.append([cat,len(z),p,float(np.median([r[-1] for r in z])) if z else None])
        if cat.endswith('-pleasant') and (len(z)<150 or p<80):passed=False
    return dict(cells=cells,total=total,ties=ties,censored=missing,eligible=passed,cut=float(threshold)),data


def later45(w,root,check,name):
    import word_table_lane as lane
    from day_archive_jobs import AREA,FILES,WIKI,opaque
    from rapid_gpu import require_pin
    from w39_standing_inputs import Q33_RECEIPT
    from w39_talk_order import SALT_PIN
    from w39_week41_gpu import talk_reader_key
    from w39_week42_lead import answer_panel,FEATURES
    from w39_leg40_gpu import hash_ids
    start=time.monotonic()
    if name=='TP208-table':
        previous=lane.read(root/'TP208-count.json')['result']
        rows=[]
        for way in ['forward','reverse']:
            if not previous[way]['eligible']:continue
            p=root/('TP208-'+way+'.npz');require_pin(p,previous[way]['valuesPin'])
            with np.load(p) as a:
                x=a['x'];y=a['y']
            if np.linalg.matrix_rank(x)!=4:raise ValueError("Singular comparison")
            rows.append([way,len(x),*np.linalg.lstsq(x,y,rcond=None)[0].tolist()])
        return dict(rows=rows,seconds=time.monotonic()-start,opened=bool(rows))
    assert name=='TP208-count'
    prev=w/'week42/interrupt-20261216/TP199-bind.json';require_pin(prev,TALK_BIND45)
    pins=lane.read(prev)['result']['pins']
    old=w.parent/'day-20261128/archive-b/jobs/Q33'
    require_pin(old/'receipt.json',Q33_RECEIPT)
    archive=AREA/WIKI;require_pin(archive,FILES[WIKI])
    salt=w.parent/'day-20261128/archive/Q33-private-salt';require_pin(salt,SALT_PIN)
    secret=salt.read_bytes()
    a,ep=answer_panel(w,'Q80',58960);b,rp=answer_panel(w,'Q81',131408)
    ratings=a|b
    assert ep==pins['Q80'] and rp==pins['Q81'] and len(ratings)==190368
    field=FEATURES.index('pleasantness')
    ids=[];people=[];prevs=[];rooms=[];blank=[];keys=[];ts=[];rage=[];pleasure=[]
    files=lane.read(old/'receipt.json')['artifacts']
    with zipfile.ZipFile(archive) as z,z.open('wiki-corpus/utterances.jsonl') as src:
        for file,pin in sorted(files.items()):
            if not file.startswith('frozen/from-') or not file.endswith('.npz'):continue
            if len(ids)%2000==0:check()
            require_pin(old/file,pin)
            with np.load(old/file,allow_pickle=False) as q:
                people.extend(q['speaker'].tolist());rooms.extend(q['conversation'].tolist())
                prevs.extend(q['reply'].tolist());blank.extend(q['blank'].tolist())
                rage.extend(q['ten'][:,5].tolist())
                for k in q['id'].tolist():
                    raw=json.loads(next(src));assert opaque(secret,'message',raw['id'])==k
                    key=talk_reader_key(raw['id']);keys.append(key);ids.append(k)
                    ts.append(float(raw['timestamp']))
                    rating=ratings.get(key)
                    pleasure.append(float(rating[field]) if rating is not None and rating[field] is not None else np.nan)
    assert len(ids)==len(set(ids))==391294 and np.isfinite(ts).all()
    lookup={key:i for i,key in enumerate(ids)}
    parent=np.array([lookup[k] if k else -1 for k in prevs])
    ordered=sorted(set(rooms),key=lambda k:hashlib.sha256(('TP79:23:'+k).encode()).digest())
    held=set(ordered[len(ordered)//2:])
    edge=[i for i,j in enumerate(parent) if j>=0 and rooms[i] in held and rooms[i]==rooms[j] and people[i]!=people[j] and not blank[i] and not blank[j]]
    # TP199-bind measured complete eight-field rows, not mere presence of an ID.
    unread=[keys[i] for i in edge if keys[i] not in ratings or not all(v is not None for v in ratings[keys[i]])]
    previousMissing=sum(k in ratings for k in unread)
    assert len(edge)==90905 and len(set(unread))==len(unread)==44216
    np.random.default_rng(0).shuffle(unread)
    path=root/'Q93-order.json'
    if path.exists():assert lane.read(path)==unread
    else:lane.write(path,unread)
    out=dict(orderPin=hash_ids(unread),rosterPin=lane.pin(path),edges=len(edge),unread=len(unread),previousMissing=previousMissing,binding=TALK_BIND45)
    mask=np.zeros(len(ids),bool);mask[edge]=True
    missing=set(unread)
    mask[[i for i in edge if keys[i] in missing]]=False
    pleasure=np.where(mask,pleasure,np.nan)
    for way in ['forward','reverse']:
        info,data=next45(edge,people,parent,np.array(ts),np.array(rage),pleasure,way=='reverse',check)
        if info['eligible']:
            rows=[[1.,same,u,np.log(h),v] for same,k in enumerate(['other-pleasant','same-pleasant']) for _,u,v,h in data[k]]
            arr=np.array(rows);p=root/('TP208-'+way+'.npz')
            with p.open('xb') as f:np.savez(f,x=arr[:,:4],y=arr[:,4])
            info['valuesPin']=lane.pin(p)
        out[way]=info
    return dict(out,seconds=time.monotonic()-start)
