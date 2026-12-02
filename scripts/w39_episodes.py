"""TP92 registered comparisons on the two nonoverlapping pooled writing studies."""

import numpy as np
import json
from scipy.stats import spearmanr

import week_spark as fit
import word_table_lane as lane
from rapid_gpu import require_pin
from rapid_nulls import heads
from tompathy_engine.packs.trigger import TAG_MAP_V2, TAGS
from w39_cards import CHANNELS
from w39_frozen import REG
from w39_rosters import staged
from w39_source import SUPPORT

GROUPS = ("Competence", "Meaning", "Belonging", "Respect", "Compassion", "Body")
NEEDS = ("autonomy", "competence", "relatedness")


def number(value, maximum=7):
    try:
        result = float(value)
    except (TypeError, ValueError):
        return np.nan
    return result if 1 <= result <= maximum else np.nan


def group_scores(linear):
    sd = linear.std(axis=0)
    if linear.shape[1] != len(TAGS) or np.any(sd == 0):
        raise ValueError("Tag head order or variance unavailable")
    z = (linear - linear.mean(axis=0)) / sd
    return np.column_stack([z[:, [TAG_MAP_V2.get(t) == f"N{i}" for t in TAGS]].mean(axis=1)
                            for i in range(1, 7)])


def measure(week, card, check):
    import op_cell_contrast as contrast
    import op_own_cross as own

    rows = staged(week, SUPPORT)
    people = np.asarray([r["writer"] for r in rows])
    if len(set(people)) != len(rows):
        raise ValueError("Episode writer occurs more than once")
    folder = week / "jobs/Q37" / SUPPORT
    rec = lane.read(folder / "done.json")
    if rec["rows"] != len(rows) or rec["source"] != SUPPORT or rec["registration"] != REG:
        raise ValueError("Q37 or source roster changed")
    data = {name: [] for name in ("id", "tagLogits", "needX", "ten", "x")}
    for filename, digest in sorted(rec["batches"].items()):
        check()
        path = folder / "batches" / filename
        require_pin(path, digest)
        with np.load(path, allow_pickle=False) as batch:
            for key in data:
                data[key].append(batch[key])
    data = {key: np.concatenate(parts) for key, parts in data.items()}
    if data["id"].tolist() != [r["id"] for r in rows]:
        raise ValueError("Writer scores do not follow the registered order")
    require_pin(fit.ROOT / "registration.json", REG)
    pins = lane.read(fit.ROOT / "registration.json")["models"]
    m = [r["measures"] for r in rows]
    def col(key):
        return np.array([number(r.get(key)) for r in m])
    def items(prefix):
        return np.mean([col(prefix + str(i)) for i in (1, 2, 3)], axis=0)
    sat = np.column_stack([items(k + "s") for k in "acr"])
    fru = np.column_stack([items(k + "f") for k in "acr"])
    balance = sat - fru
    study = col("study")
    if not np.isin(study, [1, 2, 3, 5, 6]).all():
        raise ValueError("Study code absent or outside the codebooks")
    cov = np.column_stack([study == v for v in np.unique(study)[1:]])
    support, focus = col("nscond"), col("regfoc")
    ten = data["ten"]
    def score(channel):
        return ten[:, CHANNELS.index(channel)]
    support_sum = balance.sum(axis=1)
    delta = np.nanmean(support_sum[support == 2]) - np.nanmean(support_sum[support == 1])
    eligible = np.isfinite(support_sum) & np.isin(support, (1, 2))
    control = spearmanr((score("PLAY") - score("SADNESS"))[eligible], support_sum[eligible]).statistic
    if not (delta > 0 and control > 0):
        raise ValueError("Study 2 assignment or PLAY-minus-SADNESS control did not reproduce")
    groups = group_scores(data["tagLogits"])
    out = dict(card=card, counts=dict(episodes=len(rows), writers=len(set(people)), controlWriters=int(eligible.sum()),
                  studyCounts={str(int(k)): int((study == k).sum()) for k in np.unique(study)}),
               control=dict(highMinusLow=float(delta), playMinusSadness=float(control)),
               sourcePins=dict(source=lane.pin(week / "sources" / (SUPPORT + ".json")), frozen=lane.pin(folder / "done.json")),
               tables={}, limit="These are assigned recalled episodes. Ratings are the writer's retrospective report. Each writer supplies one text.")
    if card in ("TP92b", "TP92e"):
        marked = card == "TP92b"
        answers = {}
        for job, role in (("Q39","B"),("G18","W")) if marked else (("Q41","B"),("G22","W")):
            folder = week / "jobs" / job / SUPPORT
            saved = lane.read(folder / "done.json")
            require_pin(folder / "rows.jsonl", saved["rowsPin"])
            out["sourcePins"][job] = lane.pin(folder / "done.json")
            with (folder / "rows.jsonl").open(encoding="utf8") as stream:
                values = []
                for row, rec in zip(rows, map(json.loads,stream), strict=True):
                    if rec["id"] != row["id"]:
                        raise ValueError("Need-support reader order differs")
                    values.append(rec["values"][role + ("-need" if marked else "-features")])
                answers[role] = values
        if marked:
            answers["agreed"] = [a if a==b else None for a,b in zip(answers["B"],answers["W"],strict=True)]
        for role, values in answers.items():
            if marked:
                r = np.array([[np.nan if v is None else ({"gain":1,"loss":-1,"neither":0}[v["change"]] if v["need"]==word else 0)
                              for word in ("belonging","competence")] for v in values])
                pairs = [(0,2),(1,1)]
                for key,y in (("balance",balance),("satisfaction",sat),("frustration",fru)):
                    res = own.run(r,y,pairs,people,covariates=cov,B=2000,seed=23)
                    out["tables"][role+"/"+key] = dict(result=res,verdicts=[own.verdict(res,p,"above") for p in pairs])
            else:
                features = list(lane.core.FEATURES)
                a,b = features.index("pleasantness"),features.index("unpleasantness")
                r = np.array([np.nan if v is None else v[a]-v[b] for v in values])
                out["tables"][role] = own.run(r[:,None],support_sum[:,None],[(0,0)],people,B=2000,seed=23)
        return out
    if card in ("TP110-TP92c-shuffles", "TP113-TP92c-length", "TP113-TP92c-study"):
        from w39_focus_companions import compare

        key = "promotionMinusPrevention/SEEKING minus FEAR"
        primary = lane.read(week / "cards/TP92c/result.json")["tables"][key]
        reading = score("SEEKING") - score("FEAR")
        lengths = np.array([len(r["text"].split()) for r in rows])
        out["tables"], details = compare(card, reading, focus, study, people, lengths, primary, check)
        out["counts"].update(details)
        out["limit"] = "This companion describes the sensitivity of the registered promotion contrast."
        return out
    if card == "TP92c":
        values = dict(zip(CHANNELS + GROUPS, np.column_stack((ten, groups)).T, strict=True))
        for label, codes in (("highMinusLow", support), ("promotionMinusPrevention", focus)):
            for key, value in {**values, "SEEKING minus FEAR": score("SEEKING") - score("FEAR")}.items():
                check()
                res = contrast.run(value, codes == 2, codes == 1, study, people, B=2000, seed=23)
                out["tables"][label + "/" + key] = {"result": res}
                if label == "promotionMinusPrevention" and key == "SEEKING minus FEAR":
                    out["tables"][label + "/" + key]["verdict"] = contrast.verdict(res, "higher")
        return out
    if card == "TP92a":
        require_pin(fit.MODELS / "tags.npz", pins["tags.npz"])
        with np.load(fit.MODELS / "tags.npz") as d:
            w, bias = d["weights"], d["bias"]
        if not np.allclose(data["needX"] @ w.T + bias, data["tagLogits"], rtol=1e-4, atol=1e-5):
            raise ValueError("Trained tag heads do not reproduce")
        rot = []
        for i in range(200):
            check()
            rot.append(group_scores(data["needX"] @ heads(w, "TP92", "rot", i).T))
        ask = [(2, 2), (0, 1)]
        out.update(readingOrder=GROUPS, ratingOrder=NEEDS)
        for label, y in (("balance", balance), ("satisfaction", sat), ("frustration", fru)):
            result = own.run(groups, y, ask, people, R_rot=np.asarray(rot), covariates=cov, B=2000, seed=23)
            out["tables"][label] = dict(result=result, belonging=own.verdict(result, ask[0], "above"),
                                       competence=own.verdict(result, ask[1], "inside_margin", m=.10))
        return out
    if card != "TP92d":
        raise ValueError("Unregistered episode card")
    names = ("SADNESS", "FEAR", "RAGE", "PLAY")
    require_pin(fit.MODELS / "channels.npz", pins["channels.npz"])
    with np.load(fit.MODELS / "channels.npz") as d:
        active = np.arange(9)[d["active"]].tolist()
        idx = [active.index(CHANNELS.index(n)) for n in names]
        weights = d["parameters"][:-1, idx].T
    rot = []
    for i in range(200):
        check()
        rot.append(data["x"] @ heads(weights, "TP92", "rot", i).T)
    mood = np.column_stack(((col("depressed")+col("unhappy"))/2, col("worried"),
                            (col("angry")+col("frustrated"))/2,
                            (col("happy")+col("joyful")+col("pleased")+col("enjoyment"))/4))
    for label, ii in (("bad", [0, 1, 2]), ("good", [3])):
        ask = [(k,k) for k in range(len(ii))]
        result = own.run(np.column_stack([score(names[k]) for k in ii]), mood[:,ii], ask,
                         people, R_rot=np.asarray(rot)[:,:,ii], B=2000, seed=23)
        if label == "bad":
            verdict = {names[i]: own.verdict(result, pair, "above") for i,pair in enumerate(ask)}
        else:
            p = result["pairs"][0]
            verdict = {"PLAY": None if p["own_lo"] is None or p["band_hi"] is None else
                       bool(p["own_lo"] > 0 and p["own"] > p["band_hi"])}
        out["tables"][label] = dict(readingOrder=[names[k] for k in ii], result=result, verdict=verdict)
    return out
