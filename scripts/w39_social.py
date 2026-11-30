"""CoSoWELL registered person-level social scores and session-stratified comparisons."""

import csv
import hashlib
import hmac
import json
import re
from collections import Counter

import numpy as np
from scipy.stats import spearmanr

import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from w39_cards import CHANNELS
from w39_episodes import GROUPS, group_scores
from w39_frozen import REG
from w39_source import ARCHIVE, COSO
from w39_waves import frozen

SURVEY = "363ea5e23891eefe110e24125dc79f432a0e85f1800a2c6301e1754d99ee3aa5"
SCORES = ("contact", "network", "loneliness")


def means(x, index, n):
    x = np.asarray(x, dtype=float)
    use = np.isfinite(x)
    count = np.bincount(index[use], minlength=n)
    total = np.bincount(index[use], x[use], minlength=n)
    return np.divide(total, count, where=count > 0, out=np.full(n, np.nan))


def survey(week, rows, people):
    path = ARCHIVE / COSO / "raw/cosowell_survey_v2_numericVar.csv"
    require_pin(path, SURVEY)
    salt = (week / "sources" / (COSO + ".salt")).read_bytes()
    if len(salt) != 32:
        raise ValueError("Writer-key binding unavailable")
    roster = {(r["writer"], r["session"]) for r in rows}
    index = {p:i for i,p in enumerate(people)}
    exact, seen, possible, data, ids = set(), set(), set(), [], []
    copies = ("confide_family","confide_friend","confide_colleague")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            if len({r[k] for k in copies}) != 1:
                raise ValueError("The registered three confide columns are no longer identical")
            person = hmac.new(salt,r["id"].encode(),hashlib.sha256).hexdigest()
            key = (person,r["test_session"])
            if key in seen:
                raise ValueError("Repeated survey person/session")
            seen.add(key)
            if person in index:
                possible.add(person)
            if key not in roster:
                continue
            fields = ("social_meet_freq","talk_social_network","num_friends","num_household",copies[0],
                      "companion","leftout","isolated","loneliness")
            v = np.array([np.nan if r[k] in ("","NA") else float(r[k]) for k in fields])
            if np.isfinite(v[5:8]).all() and (not np.isin(v[5:8],(1,2,3)).all() or sum(v[5:8])!=v[8]):
                raise ValueError("Loneliness sum differs from the three items")
            exact.add(key)
            data.append([*v[:5],v[5:8].sum()])
            ids.append(index[person])
    if (len(possible),len(exact),len(set(ids))) != (1356,1437,1264):
        raise ValueError("Source survey join differs from the verified person/session roster")
    a=np.array(data); idx=np.array(ids)
    person=np.column_stack([means(col,idx,len(people)) for col in a.T])
    z=(person[:,:5]-np.nanmean(person[:,:5],axis=0))/np.nanstd(person[:,:5],axis=0)
    y=np.column_stack((z[:,:2].mean(1),z[:,2:].mean(1),person[:,-1]))
    counts=Counter(Counter(ids).values())
    return y,dict(personKeyOverlap=len(possible),matchedSessions=len(exact),matchedPeople=len(set(ids)),
                  sessionsPerMatchedPerson=dict(sorted(counts.items())),confideColumnsIdentical=True,
                  usableByScore=dict(zip(SCORES,np.isfinite(y).sum(0).tolist())))


def marked(week,job,role,rows):
    folder=week/"jobs"/job/COSO
    receipt=lane.read(folder/"done.json")
    require_pin(folder/"rows.jsonl",receipt["rowsPin"])
    out=[]
    with (folder/"rows.jsonl").open(encoding="utf8") as stream:
        for item, rec in zip(rows,map(json.loads,stream),strict=True):
            if rec["id"]!=item["id"]:
                raise ValueError("Need marks differ from the personal-story roster")
            v=rec["values"][role+"-need"]
            out.append(np.nan if v is None else ({"gain":1,"loss":-1,"neither":0}[v["change"]]
                                                  if v["need"]=="belonging" else 0))
    return np.array(out)


def readout(x,y,rot=None,cov=None):
    import op_own_cross as op
    res=op.run(x[:,None],y[:,None],[(0,0)],np.arange(len(x)),R_rot=rot,
               covariates=cov,person_level=True,B=2000,seed=23)
    return res


def paired(x,y,check):
    rng=np.random.default_rng(23)
    keep=np.isfinite(x)&np.isfinite(y).all(1)
    a=x[keep]; b=y[keep]
    def diff(i):
        return float(spearmanr(a[i],b[i,0]).statistic-spearmanr(a[i],b[i,1]).statistic)
    samples=[]
    for i in range(2000):
        if i%100==0:check()
        samples.append(diff(rng.integers(0,len(a),len(a))))
    return dict(n=len(a),difference=diff(np.arange(len(a))),interval=np.quantile(samples,[.025,.975]).tolist())


def measure(week, card, check):
    import op_cell_contrast as contrast
    contrast_only = card in ("TP97b", "TP97d")
    keys = ("ten",) if contrast_only else ("ten", "tagLogits")
    rows,d=frozen(week,COSO,keys,check)
    if not contrast_only:
        from w39_coso_vectors import ORIGINAL

        _, vectors = frozen(week, COSO, ("needX",), check, job="Q37-coso-vectors", original_pin=ORIGINAL)
        d.update(vectors)
    people,idx=np.unique([r["writer"] for r in rows],return_inverse=True)
    kind=np.array([r["kind"] for r in rows])
    session=np.array([r["session"] for r in rows])
    future,past=kind=="future",kind=="past"
    def language(i):
        return np.mean([bool(re.search(r"\b(?:will|going to)\b",r["text"],re.I)) for r,ok in zip(rows,i) if ok])
    control=dict(future=language(future),past=language(past))
    if len(people)!=1506 or len(rows)!=11775 or control["future"]<=control["past"]:
        raise ValueError("CoSoWELL census or future-language control failed")
    out=dict(card=card,counts=dict(texts=len(rows),writers=len(people),kind=dict(Counter(map(str,kind)))),
             control=control,tables={},limit="These results describe the staged older-adult writing cohort. A narrative can reflect its prompt and social circumstances.")
    t=out["tables"]
    if card in ("TP97b","TP97d"):
        strata=session if card=="TP97b" else kind
        for label in CHANNELS if card=="TP97b" else ("FEAR","SADNESS"):
            groups={"futureMinusPast":(future,past)} if card=="TP97b" else {
                key:(mask&(session=="t2"),mask&(session=="t1")) for key,mask in
                (("yesterdayAndFuture",np.isin(kind,("yesterday","future"))),("distantPast",past))}
            for k,(left,right) in groups.items():
                check()
                if card=="TP97b" and label in ("SADNESS","PRIDE"):
                    k,left,right="pastMinusFuture",right,left
                res=contrast.run(d["ten"][:,CHANNELS.index(label)],left,right,strata,idx,B=2000,seed=23)
                t[k+"/"+label]={"result":res}
                pred=None
                if card=="TP97d":pred="no_higher" if k=="distantPast" else "higher"
                elif label in ("SEEKING","SADNESS","PRIDE"):pred="higher"
                if pred:t[k+"/"+label]["verdict"]=contrast.verdict(res,pred,m=.1)
        return out
    if card not in ("TP97a","TP97c"):
        raise ValueError("Unregistered social card")
    y,coverage=survey(week,rows,people)
    out["counts"].update(coverage)
    out["surveyRule"]="Exact writer/session matches. Average repeated surveys within writer, standardize each contact/network component across writers, and require every component. Count the three identical confide columns once."
    grp=group_scores(d["tagLogits"])
    pers=kind!="cookie"
    picture=~pers
    values=np.column_stack((grp,d["ten"]))
    if card=="TP97c":
        for j,label in enumerate((*GROUPS,*CHANNELS)):
            left=means(values[past,j],idx[past],len(people))
            for k,mask in (("future",future),("picture",picture)):
                right=means(values[mask,j],idx[mask],len(people))
                t["past/"+k+"/"+label]=readout(left,right)
    require_pin(fit.ROOT/"registration.json",REG)
    f=fit.MODELS/"tags.npz";require_pin(f,lane.read(fit.ROOT/"registration.json")["models"]["tags.npz"])
    with np.load(f) as h:w,b=h["weights"],h["bias"]
    if not np.allclose(d["needX"]@w.T+b,d["tagLogits"],rtol=1e-4,atol=1e-5):
        raise ValueError("Tag head does not reproduce")
    fixed=means(grp[pers,2],idx[pers],len(people))
    rot=[]
    for j in range(200):
        check()
        z=group_scores(d["needX"]@heads(w,"TP97","rot",j).T)
        rot.append(means(z[pers,2],idx[pers],len(people)))
    rr=np.asarray(rot)[:,:,None]
    cov=means(grp[picture,2],idx[picture],len(people))[:,None] if card=="TP97c" else None
    series={"frozen":fixed}
    personal=[r for r,ok in zip(rows,pers) if ok]
    for jo,ro in (("Q39","B"),("G18","W")):
        series[ro]=means(marked(week,jo,ro,personal),idx[pers],len(people))
    for arm,x in series.items():
        for j,label in enumerate(SCORES):
            check()
            res=readout(x,y[:,j],rr if arm=="frozen" else None,cov)
            pair=res["pairs"][0]
            passed=None
            if all(pair[k] is not None for k in ("own","own_lo","own_hi")):
                passed=pair["own_lo"]>0 and (arm!="frozen" or pair["own"]>pair["band_hi"])
                if label=="loneliness":
                    passed=passed or pair["own_hi"]<0 and (arm!="frozen" or pair["own"]<pair["band_lo"])
            t[arm+"/"+label]=dict(result=res,clears=bool(passed) if passed is not None else None)
        if card=="TP97a":
            for j in range(2):
                t[arm+"/"+SCORES[j]+"MinusLoneliness"]=paired(x,y[:,[j,2]],check)
    return out
