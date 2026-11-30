"""TP107 writer-disjoint benchmarks using the author's unchanged ridge operator."""

import numpy as np

from w39_cards import event_inputs
from w39_episodes import group_scores, number
from w39_event import FEATURES, RATINGS
from w39_source import SCALES, SUPPORT, WAVES
from w39_waves import NAMES, frozen, per_text
from tompathy_engine.packs.trigger import TAGS


def measure(week, card, check):
    import op_taught as op
    if card == "TP107a":
        rows, d = frozen(week, WAVES, ("x","ten","worry"), check)
        _, (who,wave,_), y, obs, x = per_text(rows,d)
        names, strata = SCALES, wave
        fixed = np.full(y.shape, np.nan)
        for k, ch in zip(SCALES[:7], ("worry","RAGE","DISGUST","FEAR","FEAR","SADNESS","PLAY"), strict=True):
            fixed[:, names.index(k)] = obs[:,NAMES.index(ch)]
    elif card == "TP107b":
        rows, d = frozen(week, SUPPORT, ("x","tagLogits"), check)
        groups = group_scores(d["tagLogits"])
        x = d["x"]
        who = np.unique([r["writer"] for r in rows],return_inverse=True)[1]
        m = [r["measures"] for r in rows]
        strata = np.asarray([int(float(r["study"])) for r in m])
        def items(key):
            return [np.mean([number(r.get(key+str(i))) for i in (1,2,3)]) for r in m]
        sat = np.array([items(c+"s") for c in "acr"]).T
        fru = np.array([items(c+"f") for c in "acr"]).T
        y = np.column_stack((sat,fru,sat-fru))
        names = [k+"/"+n for k in ("satisfaction","frustration","balance") for n in ("autonomy","competence","relatedness")]
        fixed = np.full_like(y,np.nan)
        for i in (0,3,6):
            fixed[:,i+1] = d["tagLogits"][:, TAGS.index("curiosity")]
            fixed[:,i+2] = groups[:,2]
    elif card == "TP107c":
        e,d,_ = event_inputs(week)
        x,y,names,strata = d["x"],e["Y"],RATINGS,None
        who = np.unique(e["writer"],return_inverse=True)[1]
        fixed = np.full_like(y,np.nan)
        for j,k in enumerate(FEATURES):
            fixed[:,names.index(k)] = e["B"][:,j]
    else:
        raise ValueError("Unregistered taught-head study")
    check()
    r = op.run(x,y,who,fixed=fixed,strata=strata,n_perm=200,B=2000,seed=23)
    verdicts = {name: {k:op.verdict(r,j,k) for k in ("readable","taught_beats_fixed")}
                for j,name in enumerate(names)}
    if card == "TP107a":
        c = r["columns"][names.index("happiness")]
        if c["r_taught"] is None or c["band_hi"] is None or c["r_taught"] <= c["band_hi"]:
            raise ValueError("TP107 held-out happiness control failed")
    return dict(card=card, counts=dict(texts=len(x),writers=len(np.unique(who)),
                missingTargets=(~np.isfinite(y)).sum(0).tolist()), control=dict(happinessControl="passed" if card=="TP107a" else "bound to TP107a"),
                ratings=names, tables=r, verdicts=verdicts,
                limit="A head can learn a dataset's prompt. These held-out-writer results do not establish transfer to another source.")
