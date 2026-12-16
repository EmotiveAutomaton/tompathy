"""TP194. Keep TP178's fixed writer folds, paired draws and correction assumptions."""
import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_leg40 import write
from w39_week42_topup_lag import corrected, operator, transition_panel, writer_draws

PARENTS = {
    "TP178-waves": "1d633aa8b00a89f745642d429d4387d91ac71d296b75bef97db3e6100a9cff68",
    "TP178-factor-validity": "9b13d2a855ee3f2e13a46173a4a8ec801dd4ff05f0a5425044feffcbd45796f5",
}


def interval(point, draws, defined):
    """Exclude only undefined factors. Exactly one percent is already too many."""
    values = np.asarray(draws, float)
    ok = np.asarray(defined, bool)
    if (values.ndim != 1 or values.shape != ok.shape or not len(values)
            or not np.isfinite(point) or not np.isfinite(values[ok]).all()):
        raise ValueError("Invalid conditional skill or bootstrap draw")
    omitted = int((~ok).sum())
    bounds = None
    if 100 * omitted < len(values):
        bounds = np.quantile(values[ok], [.025, .975]).tolist()
    return dict(estimate=float(point), interval=bounds, draws=len(values), omitted=omitted)


def measure(week, name, dest, check):
    for k, pin in PARENTS.items():
        require_pin(week / "cards" / k / "result.json", pin)
    if name == "TP194-raw":
        parent = week / "cards/TP194-arm/result.json"
        arm = lane.read(parent)
        path = parent.parent / "raw.json"
        require_pin(path, arm["rawPin"])
        raw = lane.read(path)
        if raw["parents"] != PARENTS or raw["inputs"] != arm["inputs"]:
            raise ValueError("Unpaired current-score forecasts")
        return dict(raw, armPin=lane.pin(parent))
    if name != "TP194-arm":
        raise ValueError(name)
    prior = lane.read(week / "cards/TP178-waves/result.json")
    audit = lane.read(week / "cards/TP178-factor-validity/result.json")["checks"]["current-score"]
    panel, settings, pins = transition_panel(week, check)
    current, later, reading, features, groups, folds = panel
    if prior["pins"] != pins or prior["writers"] != settings["writers"] or len(later) != 2304:
        raise ValueError("TP178 population changed")
    op = operator(week)
    draws = writer_draws(groups, 0, 2000)
    reliability = [1., settings["agreement"]]
    early, paired = corrected(op, current, reading, features, reliability, groups, folds, draws)
    check()
    y = later[:, None]
    plain = np.column_stack((features, current))
    rel = np.asarray([*reliability, settings["scoreRepeat"]])
    a, _ = op._blocks(reading, len(y), 5, "reading", False)
    b, _ = op._blocks(plain, len(y), 5, "plain", True)
    preds = [op._oof(y, block, folds, 5, 1.)[:, 0] for block in (a, b, a + b)]
    xb = np.hstack(b)
    xb = np.where(np.isfinite(xb), xb, np.nanmean(xb, axis=0))

    def skill(ix):
        scores = [op._spear(p[ix], later[ix]) for p in preds]
        if not np.isfinite(scores).all():
            raise ValueError("Undefined held-out skill")
        ra, rb, both = (max(0., val) for val in scores)
        ratio = op._factor(xb[ix], later[ix], rel)
        adj = ra - min(1., rb * ratio) if np.isfinite(ratio) else np.nan
        return [*scores, ra - rb, both - rb, ratio, adj]

    point = np.array(skill(slice(None)))
    sampled = []
    for i, ix in enumerate(draws):
        if i % 100 == 0:
            check()
        sampled.append(skill(ix))
    sampled = np.asarray(sampled)
    keep = np.isfinite(sampled[:, 5])
    old = prior["fits"]["current-score"]
    if (int((~keep).sum()) != audit["undefined"] or len(draws) != audit["draws"]
            or not np.allclose([point[5], point[6], early, point[6]-early],
                               [audit["point"], old["later"], old["current"], old["difference"]],
                               rtol=0, atol=1e-12)):
        raise ValueError("TP178 point or factor audit differs")
    info = dict(writers=settings["writers"], transitions=len(later), parents=PARENTS, inputs=pins,
                folds=5, draws=len(draws), seed=0, scoreRepeat=settings["scoreRepeat"],
                agreement=settings["agreement"])
    raw = {key: interval(point[j], sampled[:, j], np.ones(len(draws), bool))
           for j, key in enumerate(["reading", "plain", "joint", "lead", "adds"])}
    path = dest / "raw.json"
    write(path, dict(info, estimates=raw, limit="Signed held-out Spearman skills. Lead is reading minus "
                     "plain and adds is joint minus plain, flooring skills at zero for differences. "
                     "The plain features include current worry. No reliability correction."))
    return dict(info, rawPin=lane.pin(path), factor=float(point[5]), earlier=early,
                conditional=interval(point[6], sampled[:, 6], keep),
                pairedChange=interval(point[6]-early, sampled[:, 6]-paired, keep),
                limit="Leave out only undefined factors. Withhold intervals at or above 1% undefined. "
                      "Across-wave stability may understate reliability. This is a revised interval "
                      "for a prior arm, not a new outcome or a decision.")

