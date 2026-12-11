"""TP156, compare fixed negotiation forecasts with log word count on identical folds."""

import gzip
import json
from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_week41_dyads import topic_inputs
from w39_week41_topics import writer_means


def partner_liking(week, check):
    """Compare held-out forecasts from individual readings with turn length on the same dialogues."""
    import op_topics_extra as op
    from scipy import sparse
    from w39_cards import CHANNELS
    from w39_episodes import GROUPS, group_scores
    from w39_leg40_negotiation import LIKING
    from w39_leg40_partner import partner_outcome
    from w39_week41_dyads import turn_roles

    parent = week / "cards/TP129-partner/result.json"
    saved = lane.read(parent)
    test = lane.read(week / "week41/selftests/topics_extra.json")
    require_pin(Path(op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Unqualified baseline operator")
    roster, who = turn_roles(week)
    folder = week / "leg40/inputs/Q62-source"
    require_pin(folder / "done.json", saved["q62Pin"])
    channels, logits = [], []
    pos = 0
    for name, h in sorted(lane.read(folder / "done.json")["batches"].items()):
        check()
        require_pin(folder / name, h)
        with np.load(folder / name, allow_pickle=False) as z:
            end = pos + len(z["who"])
            if not np.array_equal(z["who"], roster[pos:end]):
                raise ValueError("Q62 dialogue and role order differs")
            channels.append(z["ten"])
            logits.append(z["tagLogits"])
            pos = end
    if pos != len(who) or np.any(np.bincount(who) == 0):
        raise ValueError("Missing turns or roles in the original negotiation panel")
    means = sparse.csr_matrix(
        (1 / np.bincount(who)[who], (who, np.arange(pos))),
        shape=(int(who.max()) + 1, pos),
    )
    features = means @ np.column_stack(
        (np.concatenate(channels), group_scores(np.concatenate(logits)))
    )
    length, turn_pin = negotiation_lengths(week, who)
    raw = week.parent / "readers/data/casino/data/casino.json"
    require_pin(raw, saved["sourcePin"])
    outcomes = [
        [
            d["participant_info"][r]["outcomes"]
            for r in ("mturk_agent_1", "mturk_agent_2")
        ]
        for d in lane.read(raw)
    ]
    points = np.array([[v["points_scored"] for v in pair] for pair in outcomes], float)
    likes = np.array(
        [[1 + LIKING.index(v["opponent_likeness"]) for v in pair] for pair in outcomes],
        float,
    )
    y, _ = partner_outcome(points, likes)
    n = len(points)
    names = CHANNELS + GROUPS
    if (
        n != saved["dialogues"]
        or features.shape != (2 * n, len(names))
        or pos != saved["turns"]
    ):
        raise ValueError("Original liking panel does not bind")
    inputs = np.column_stack((length, features))
    fold = np.empty(n, int)
    fold[np.random.default_rng(41).permutation(n)] = np.arange(n) % 5
    predictions = np.full_like(inputs, np.nan)
    # The original association had no predictive folds. Hold out both partners,
    # including for the points adjustment, in this paired forecasting comparison.
    evaluation = np.empty(2 * n)
    for f in range(5):
        check()
        tr, te = fold != f, fold == f
        coeff = np.linalg.lstsq(
            np.column_stack((np.ones(2 * sum(tr)), points[tr].ravel())),
            likes[tr].ravel(),
            rcond=None,
        )[0]
        adjusted = (likes - coeff[0] - coeff[1] * points)[:, ::-1].ravel()
        train, test_rows = tr.repeat(2), te.repeat(2)
        evaluation[test_rows] = adjusted[test_rows]
        for j in range(inputs.shape[1]):
            x = inputs[:, j : j + 1]
            predictions[test_rows, j] = op._fit_predict(
                [x[train]], [[x[test_rows]]], adjusted[train, None], 1.0
            )[0].ravel()
    draws = np.random.default_rng(23).integers(0, n, size=(2000, n))
    multiplicities = (
        np.bincount((draws + n * np.arange(2000)[:, None]).ravel(), minlength=n * 2000)
        .reshape(2000, n)
        .repeat(2, axis=1)
    )
    plain = op._spear(predictions[:, 0], evaluation)
    base = op._boot_spear(predictions[:, 0], evaluation, multiplicities)
    result = []
    for j, name in enumerate(names):
        check()
        original = op._spear(features[:, j], y)
        if not np.isclose(original, saved["rows"][name]["own"], atol=1e-10, rtol=0):
            raise ValueError("Original liking correlation differs for " + name)
        pred = predictions[:, j + 1]
        skill = op._spear(pred, evaluation)
        delta = op._boot_spear(pred, evaluation, multiplicities) - base
        if not np.isfinite(delta).all():
            raise ValueError("Invalid paired bootstrap")
        result.append(
            {
                "reading": name,
                "original": original,
                "skill": skill,
                "plain": plain,
                "gain": skill - plain,
                "interval": np.quantile(delta, [0.025, 0.975]).tolist(),
            }
        )
    return {
        "parentPin": lane.pin(parent),
        "turnPin": turn_pin,
        "operatorPin": saved["operatorPin"],
        "baselineOperatorPin": test["sha256"],
        "dialogues": n,
        "roles": len(y),
        "turns": pos,
        "draws": 2000,
        "rows": result,
        "limit": "TP129 reported associations without prediction folds. Both forecasts here use identical dialogue-held-out folds and a training-only points adjustment. Mean log turn length is available; paired B valence is unavailable. Unique speakers across dialogues are unknown.",
    }


def negotiation(week, check):
    import op_topics_extra as op

    parent = week / "cards/TP141-negotiation/result.json"
    prior = lane.read(parent)
    require_pin(Path(op.__file__), prior["operatorPin"])
    saved = prior["tables"]["32"]["combined"]
    data, who, scores, _ = topic_inputs(week, check)
    plain, turn_pin = negotiation_lengths(week, who)
    rows = comparison(
        data,
        who,
        scores,
        np.zeros(len(who), int),
        plain,
        32,
        prior["scoreNames"],
        saved,
        check,
    )
    return {
        "parentPin": lane.pin(parent),
        "turnPin": turn_pin,
        "operatorPin": prior["operatorPin"],
        "roles": len(plain),
        "dialogues": 1030,
        "turns": len(who),
        "draws": 2000,
        "rows": rows,
        "baseline": "Role mean of log word count per ordinary turn. The saved negotiation passes supply no paired B pleasantness and unpleasantness ratings.",
        "limit": "Original five dialogue-role folds and role bootstrap. Repeat speakers across bargains cannot be identified, and a partner can appear in another fold.",
    }


def negotiation_lengths(week, who):
    manifest = week / "leg40/inputs/q62-turns.json"
    meta = lane.read(manifest)
    path = manifest.parent / meta["file"]
    require_pin(path, meta["sha256"])
    with gzip.open(path, "rt", encoding="utf8") as f:
        lengths = []
        for person, (dialogue, role, text) in zip(who, map(json.loads, f), strict=True):
            if 2 * dialogue + role != person or not text.split():
                raise ValueError("Length feature differs from original Q62 order")
            lengths.append(np.log(len(text.split())))
    keep = np.ones(len(who), dtype=bool)
    plain = writer_means(np.array(lengths)[:, None], who, keep)
    return plain, meta["sha256"]


def comparison(data, who, scores, text_type, plain, k, names, saved, check, *, retain_forecasts=False):
    import op_topics_extra as op

    tags = writer_means(data["tags"], who, np.ones(len(who), dtype=bool))
    # Use the parent's aggregation even for repeated ratings. Taking a writer's
    # first row can change exact ties in the resulting Spearman ranks.
    y = np.column_stack(
        [
            writer_means(col[:, None], who, np.isfinite(col))[:, 0]
            for col in np.asarray(scores, dtype=float).T
        ]
    )
    pf = op.prepare(data["x"], who, text_type, k=k, seed=41)
    if pf["void"] or len(pf["folds"]) != 5 or not np.array_equal(pf["wid"], who):
        raise ValueError("Original topic folds unavailable")
    predictions = {
        k: np.full_like(y, np.nan) for k in ("topics", "extra", "both", "plain")
    }
    for fold in pf["folds"]:
        check()
        train, test = fold["wtr"], fold["wte"]
        blocks = {
            "topics": [fold["Mall"]],
            "extra": [tags],
            "both": [fold["Mall"], tags],
            "plain": [plain],
        }
        for key, values in blocks.items():
            for j in range(y.shape[1]):
                available = train[np.isfinite(y[train, j])]
                train_blocks = [v[available] for v in values]
                test_blocks = [v[test] for v in values]
                if key == "plain" and not np.isfinite(plain).all():
                    mean = np.nanmean(train_blocks[0], axis=0)
                    if not np.isfinite(mean).all():
                        raise ValueError(
                            "A baseline feature has no observed training writers"
                        )
                    train_blocks = [
                        np.where(np.isfinite(train_blocks[0]), train_blocks[0], mean)
                    ]
                    test_blocks = [
                        np.where(np.isfinite(test_blocks[0]), test_blocks[0], mean)
                    ]
                predictions[key][test, j] = op._fit_predict(
                    train_blocks,
                    [test_blocks],
                    y[available, j : j + 1],
                    1.0,
                )[0].ravel()
    if retain_forecasts:
        folds = np.full(len(y), -1, dtype=int)
        for i, fold in enumerate(pf["folds"]):
            if np.any(folds[fold["wte"]] != -1):
                raise ValueError("Writer appears twice in original test folds")
            folds[fold["wte"]] = i
        if np.any(folds < 0):
            raise ValueError("Original test folds omit a writer")
        for j, target in enumerate(names):
            mask = np.isfinite(y[:, j])
            for key in ("topics", "extra", "both"):
                pred = predictions[key][mask, j]
                skill = op._spear(pred, y[mask, j])
                expected = saved[target][key]
                if not np.isfinite(pred).all() or not np.isclose(skill, expected, rtol=0, atol=1e-10):
                    raise ValueError(f"Rebuilt {target}/{key} skill {skill!r} differs from original {expected!r}")
        return y, folds, {key: predictions[key] for key in ("topics", "extra", "both")}
    n = len(y)
    draws = np.random.default_rng([41, 2]).integers(0, n, (2000, n))
    counts = np.bincount(
        (draws + n * np.arange(2000)[:, None]).ravel(), minlength=n * 2000
    ).reshape(2000, n)
    rows = []
    for j, target in enumerate(names):
        mask = np.isfinite(y[:, j])
        actual = y[mask, j]
        simple = predictions["plain"][mask, j]
        simple_skill = op._spear(simple, actual)
        boot = op._boot_spear(simple, actual, counts[:, mask])
        for key in ("topics", "extra", "both"):
            check()
            pred = predictions[key][mask, j]
            skill = op._spear(pred, actual)
            if not np.isfinite(pred).all() or not np.isclose(
                skill, saved[target][key], rtol=0, atol=1e-10
            ):
                raise ValueError(
                    f"Held-out {target}/{key} skill {skill!r} differs from "
                    f"the parent {saved[target][key]!r}"
                )
            delta = op._boot_spear(pred, actual, counts[:, mask]) - boot
            interval = np.quantile(delta, [0.025, 0.975]).tolist()
            rows.append(
                {
                    "target": target,
                    "reading": key,
                    "original": float(skill),
                    "plain": float(simple_skill),
                    "gain": float(skill - simple_skill),
                    "interval": interval,
                }
            )
    return rows


def public_baseline(week, name, check):
    """Compare the original author forecasts with length on the identical source roster."""
    import op_topics_extra as op
    from w39_week41_public_topics import source

    slug = name.rsplit("-", 1)[-1]
    parent = week / f"cards/TP141-{slug}/result.json"
    original = lane.read(parent)
    test = lane.read(week / "week41/selftests/topics_extra.json")
    require_pin(Path(op.__file__), original["operatorPin"])
    if not test["passed"] or test["sha256"] != original["operatorPin"]:
        raise ValueError("The registered topic operator has no matching selftest")
    calibration = week / f"week41/verified/35/TP158-TP141-{slug}.json"
    require_pin(calibration, original["madePin"])
    data, who, scores = source(week, slug, lane.read(calibration), check)
    if slug == "forum":
        intake = week / "cards/TP137-intake"
        panel = intake / "rows.npz"
        require_pin(panel, lane.read(intake / "result.json")["privateTablePin"])
        with np.load(panel, allow_pickle=False) as rows:
            author = rows["author"]
            selected = np.bincount(author)[author] >= 5
            words = rows["words"][selected]
        baseline = "Mean log words per direct reply. The saved argument-strength and need marks supply no paired valence."
        limit = "The award share depends on the threads an author chose."
    else:
        folder = week / "copies/TP108"
        panel = folder / "observed.npz"
        require_pin(panel, lane.read(folder / "inputs.json")["arrayPin"])
        with np.load(panel, allow_pickle=False) as rows:
            author, flag = rows["speaker"], rows["admin"]
            total = np.bincount(author)
            positive = np.bincount(author, weights=flag)
            selected = ((total >= 20) & ((positive == total) | (positive == 0)))[author]
            words = rows["length"][selected]
        baseline = "Mean log words per talk-page message. Count an empty message as one word for the logarithm. No paired reader-B valence is available."
        limit = "Only speakers with stable administrator status and at least 20 messages qualify."
    authors = np.unique(author[selected], return_inverse=True)[1]
    if (
        not np.array_equal(authors, who)
        or np.any(words < (1 if slug == "forum" else 0))
        or len(who) != original["texts"]
        or len(np.unique(who)) != original["people"]
    ):
        raise ValueError("Length and topic panels differ")
    plain = writer_means(
        np.log(np.maximum(1, words))[:, None], who, np.ones(len(who), bool)
    )
    result = comparison(
        data,
        who,
        scores,
        np.zeros(len(who), int),
        plain,
        32,
        original["scoreNames"],
        original["tables"]["32"]["combined"],
        check,
    )
    return {
        "parentPin": lane.pin(parent),
        "operatorPin": test["sha256"],
        "intakeTablePin": lane.pin(panel),
        "calibrationPin": lane.pin(calibration),
        "people": len(plain),
        "texts": len(who),
        "draws": 2000,
        "zeroWordMessages": int(np.sum(words == 0)),
        "baseline": baseline,
        "limit": limit + " Intervals resample authors with their forecasts fixed.",
        "rows": result,
    }


def survey_baselines(week, name, check):
    import op_topics_extra as op
    from scipy.special import expit
    from w39_leg40_topics import source_panel
    from w39_source import SUPPORT, WAVES
    from w39_waves import frozen
    from w39_worry_followup import load_answers

    slug = name.rsplit("-", 1)[-1]
    parent = week / "cards" / ("TP141-" + slug) / "result.json"
    saved = lane.read(parent)
    require_pin(Path(op.__file__), saved["operatorPin"])
    if slug == "waves":
        source = WAVES
        rows, data, who, types, y, names, _ = source_panel(week, source, check)
        data["tags"] = expit(data["tagLogits"])
        has_q41 = np.array([r["kind"] == "event" for r in rows])
    else:
        source = SUPPORT
        rows, data = frozen(week, source, ("x", "tags"), check)
        _, who = np.unique([r["writer"] for r in rows], return_inverse=True)
        types = np.zeros(len(rows), int)
        names = ["competence", "relatedness"]
        y = np.array([[float(r["measures"][key]) for key in names] for r in rows])
        has_q41 = np.ones(len(rows), bool)
    if (
        len(rows) != saved["texts"]
        or len(np.unique(who)) != saved["people"]
        or names != saved["scoreNames"]
    ):
        raise ValueError("Questionnaire panel differs from original")
    q41 = week / "jobs/Q41" / source
    answers = load_answers(
        q41,
        [r for r, included in zip(rows, has_q41, strict=True) if included],
        "B-features",
    )
    keys = list(lane.core.FEATURES)
    valence = np.full(len(rows), np.nan)
    valence[has_q41] = [
        np.nan
        if a is None
        else a[keys.index("pleasantness")] - a[keys.index("unpleasantness")]
        for a in answers
    ]
    lengths = np.array([len(r["text"].split()) for r in rows])
    if not (lengths > 0).all():
        raise ValueError("Empty original text")
    simple = np.column_stack(
        (
            writer_means(np.log(lengths)[:, None], who, np.ones(len(who), bool)),
            writer_means(valence[:, None], who, np.isfinite(valence)),
        )
    )
    result = []
    for topics, original in saved["tables"].items():
        if original["void"]:
            continue
        for row in comparison(
            data, who, y, types, simple, int(topics), names, original["combined"], check
        ):
            result.append({"topics": int(topics), **row})
    return {
        "parentPin": lane.pin(parent),
        "readerPin": lane.pin(q41 / "done.json"),
        "operatorPin": saved["operatorPin"],
        "texts": len(rows),
        "people": len(simple),
        "valenceTexts": int(np.isfinite(valence).sum()),
        "valenceWriters": int(np.isfinite(simple[:, 1]).sum()),
        "draws": 2000,
        "rows": result,
        "baseline": "Mean log words per text and mean available reader B pleasantness minus unpleasantness. Missing writer valence receives the scored training fold mean.",
        "limit": saved["limit"]
        + (" Reader B rated life-event texts only." if slug == "waves" else ""),
    }


def saved_topic_forecasts(week, name, check):
    """Compare TP117's saved writer forecasts to a ridge fit on its original folds."""
    import op_topics as topic
    import op_topics_extra as plain_op
    from w39_leg40_topics import source_panel
    from w39_source import COSO, WAVES
    from w39_worry_followup import load_answers

    slug = name.rsplit("-", 1)[1]
    source = {"waves": WAVES, "coso": COSO}[slug]
    folder = week / "cards" / ("TP117-" + slug)
    parent = lane.read(folder / "result.json")
    require_pin(Path(topic.__file__), parent["operatorPin"])
    test = lane.read(week / "week41/selftests/topics_extra.json")
    require_pin(Path(plain_op.__file__), test["sha256"])
    if not test["passed"]:
        raise ValueError("Plain-feature operator failed its selftest")
    records, data, who, _, scores, names, _ = source_panel(week, source, check)
    n = int(who.max()) + 1
    if (len(who), n, names) != (
        parent["counts"]["texts"],
        parent["counts"]["writers"],
        parent["counts"]["scoreNames"],
    ) or not np.isfinite(data["x"]).all():
        raise ValueError("Writer or topic-input census differs")
    lengths = np.asarray([len(row["text"].split()) for row in records])
    if (lengths == 0).any():
        raise ValueError("Empty source text in the TP117 panel")
    features = [writer_means(np.log(lengths)[:, None], who, np.ones(len(who), bool))]
    valence_count = 0
    source_pins = {}
    if source == WAVES:
        mask = np.array([row["kind"] == "event" for row in records])
        q41 = week / "jobs/Q41" / source
        answers = load_answers(
            q41,
            [r for r, keep in zip(records, mask, strict=True) if keep],
            "B-features",
        )
        features_order = list(lane.core.FEATURES)
        valence = np.full(len(who), np.nan)
        valence[mask] = [
            np.nan
            if a is None
            else a[features_order.index("pleasantness")]
            - a[features_order.index("unpleasantness")]
            for a in answers
        ]
        valence_count = int(np.isfinite(valence).sum())
        features.append(writer_means(valence[:, None], who, np.isfinite(valence)))
        source_pins["Q41"] = lane.pin(q41 / "done.json")
    plain = np.column_stack(features)
    targets = np.column_stack(
        [writer_means(s[:, None], who, np.isfinite(s))[:, 0] for s in scores.T]
    )
    folds = np.empty(n, int)
    folds[np.random.default_rng([23, 0]).permutation(n)] = np.arange(n) % 5
    pred = np.full_like(targets, np.nan)
    for j, y in enumerate(targets.T):
        for f in range(5):
            check()
            train = (folds != f) & np.isfinite(y)
            test_rows = folds == f
            if train.sum() < 3:
                continue
            mean = np.nanmean(plain[train], axis=0)
            if not np.isfinite(mean).all():
                raise ValueError("A training fold has no observed plain feature")
            x = np.where(np.isfinite(plain), plain, mean)
            pred[test_rows, j] = plain_op._fit_predict(
                [x[train]], [[x[test_rows]]], y[train, None], 1.0
            )[0].ravel()
    samples = np.random.default_rng([23, 2]).integers(0, n, (2000, n))
    counts = np.bincount(
        (samples + n * np.arange(2000)[:, None]).ravel(), minlength=2000 * n
    ).reshape(2000, n)
    rows, void, pins = [], {}, {}
    for key, cell in parent["tables"].items():
        result = cell["result"]
        if result["void"]:
            void[key] = result["reason"]
            continue
        path = folder / "writer-rows" / (key + ".json")
        saved = lane.read(path)
        pins[key] = lane.pin(path)
        if not (
            saved["ids"] == list(range(n))
            and np.array_equal(folds, saved["fold"])
            and np.array_equal(np.bincount(who), saved["n_texts"])
            and result["score_names"] == names
        ):
            raise ValueError(
                "Saved predictions have different people, folds or outcomes"
            )
        for j, target in enumerate(names):
            check()
            old = np.asarray(saved["pred"][j], float)
            y = targets[:, j]
            ok = np.isfinite(y) & np.isfinite(old)
            prior = result["stage1"][target]
            if ok.sum() != prior["n"] or not np.isfinite(pred[ok, j]).all():
                raise ValueError("Outside-score availability differs")
            if prior["skill"] is None:
                void[key + "/" + target] = "The original skill was unavailable."
                continue
            old_skill = topic._spear(old[ok], y[ok])
            if not np.isclose(old_skill, prior["skill"], atol=1e-10, rtol=0):
                raise ValueError(
                    "Original topic forecast skill differs for " + key + "/" + target
                )
            baseline = pred[ok, j]
            base_skill = topic._spear(baseline, y[ok])
            delta = topic._boot_spear(
                old[ok], y[ok], counts[:, ok]
            ) - topic._boot_spear(baseline, y[ok], counts[:, ok])
            if not np.isfinite(delta).all():
                raise ValueError("Undefined paired bootstrap")
            rows.append(
                {
                    "fit": key,
                    "target": target,
                    "people": int(ok.sum()),
                    "original": float(old_skill),
                    "plain": float(base_skill),
                    "gain": float(old_skill - base_skill),
                    "interval": np.quantile(delta, [0.025, 0.975]).tolist(),
                }
            )
    return {
        "parentPin": lane.pin(folder / "result.json"),
        "operatorPin": parent["operatorPin"],
        "predictions": pins,
        "sourcePins": source_pins,
        "people": n,
        "texts": len(who),
        "valenceTexts": valence_count,
        "rows": rows,
        "void": void,
        "draws": 2000,
        "baseline": "Mean log words per text. Worry Waves additionally uses available reader B event valence with training-fold mean imputation.",
        "limit": "Paired intervals resample writers with their forecasts fixed. Topic counts and text-type adjustments share the same people and folds.",
    }


def heldout_competence_baseline(week, check, *, transfer=False):
    """Fit the plain model on the original TP121 training writers for either comparison."""
    import hashlib

    import op_taught
    import op_topics_extra as op
    from w39_episodes import number
    from w39_source import SUPPORT
    from w39_waves import frozen
    from w39_worry_followup import load_answers

    parent = week / "cards/TP121/result.json"
    prior = lane.read(parent)
    head = parent.parent / "competence-direction.npz"
    require_pin(head, prior["directionPin"])
    proof = lane.read(week / "week41/selftests/topics_extra.json")
    require_pin(Path(op.__file__), proof["sha256"])
    if not proof["passed"]:
        raise ValueError("Plain-feature operator failed its selftest")
    rows, saved = frozen(week, SUPPORT, ("x",), check)
    ids = [r["writer"] for r in rows]
    who = np.unique(ids, return_inverse=True)[1]
    order = sorted(
        range(len(ids)),
        key=lambda i: hashlib.sha256(("TP121:23:" + ids[i]).encode()).digest(),
    )
    n = prior["counts"]["train"]
    tr, te = np.array(order[:n]), np.array(order[n:])
    if len(set(ids)) != len(rows) or (n, len(te)) != (772, 332):
        raise ValueError("Original competence split differs")
    with np.load(head, allow_pickle=False) as h:
        if not np.array_equal(h["train"], who[tr]):
            raise ValueError("Different writers taught the saved competence direction")
        mu, sd, direction = h["mu"], h["sd"], h["direction"]
    q41 = week / "jobs/Q41" / SUPPORT
    answers = load_answers(q41, rows, "B-features")
    fields = list(lane.core.FEATURES)
    valence = np.array(
        [
            np.nan
            if a is None
            else a[fields.index("pleasantness")] - a[fields.index("unpleasantness")]
            for a in answers
        ]
    )
    length = np.array([len(r["text"].split()) for r in rows])
    if np.any(length == 0):
        raise ValueError("An original competence report is empty")
    ratings = np.array(
        [
            np.mean([number(r["measures"].get("cs" + str(i))) for i in (1, 2, 3)])
            - np.mean([number(r["measures"].get("cf" + str(i))) for i in (1, 2, 3)])
            for r in rows
        ]
    )
    study = np.array([int(float(r["measures"]["study"])) for r in rows])
    train = tr[np.isfinite(ratings[tr])]
    train_mean = np.nanmean(valence[train])
    if not np.isfinite(train_mean):
        raise ValueError("No training-fold valence")
    x = np.column_stack(
        (np.log(length), np.where(np.isfinite(valence), valence, train_mean))
    )
    target = op_taught._prep_y(ratings[train, None], study[train])
    binding = {
        "parentPin": lane.pin(parent),
        "directionPin": lane.pin(head),
        "plainOperatorPin": proof["sha256"],
        "readerPin": lane.pin(q41 / "done.json"),
        "trainingWriters": len(tr),
        "trainingWithOutcome": len(train),
    }
    if transfer:
        from w39_cards import event_inputs
        from w39_event import RATINGS

        events, encoded, _ = event_inputs(week)
        writers = events["writer"]
        if len(writers) != prior["counts"]["events"] or (
            len(writers),
            len(np.unique(writers)),
        ) != (6600, 2379):
            raise ValueError("TP121 event roster differs")
        plain, source = event_plain_rows(week, events["id"])
        valid = np.isfinite(plain[:, 1])
        plain[~valid, 1] = train_mean
        pred = op._fit_predict([x[train]], [[plain]], target, 1.0)[0].ravel()
        measured = ((encoded["x"] - mu) / sd) @ direction
        tables = {}
        for label in ("self_control", "effort"):
            actual = events["Y"][:, RATINGS.index(label)]
            cell = prior["tables"]["events/" + label]["cell"]
            tables[label] = competence_comparison(
                measured, pred, actual, writers, cell, check
            )
        return {
            **binding,
            "sourcePin": lane.pin(source),
            "eventAnswersPin": lane.pin(week / "copies/events.json"),
            "eventVectorsManifestPin": lane.pin(week / "copies/carry/manifest.json"),
            "texts": len(writers),
            "writers": len(np.unique(writers)),
            "valenceTexts": int(valid.sum()),
            "draws": 2000,
            "tables": tables,
            "limit": "Both predictions transfer from need-support training writers. The event targets supply only the evaluation. Each paired interval resamples whole event writers with both forecasts fixed.",
        }
    measured = ((saved["x"][te].astype(float) - mu) / sd) @ direction
    simple = op._fit_predict([x[train]], [[x[te]]], target, 1.0)[0].ravel()
    cell = prior["tables"]["support/competence"]["cell"]
    result = competence_comparison(
        measured, simple, ratings[te], np.arange(len(te)), cell, check
    )
    return {
        **binding,
        **result,
        "heldoutWriters": len(te),
        "valenceTexts": int(np.isfinite(valence).sum()),
        "draws": 2000,
        "limit": "One episode per writer. Only the original training writers supply outcome centering, missing-valence imputation and the simple-feature fit. This row covers held-out need support. Event transfer has its own targets.",
    }


def competence_comparison(measured, plain, actual, writers, cell, check):
    import op_topics_extra as op

    if not (np.isfinite(measured).all() and np.isfinite(plain).all()):
        raise ValueError("Incomplete predictions on the original TP121 roster")
    good = np.isfinite(actual)
    y, observed, simple = actual[good], measured[good], plain[good]
    groups, index = np.unique(writers[good], return_inverse=True)
    n = len(groups)
    rho = op._spear(observed, y)
    if int(good.sum()) != cell["n"] or not np.isclose(
        rho, cell["own"], atol=1e-10, rtol=0
    ):
        raise ValueError(
            "The saved competence direction failed to reproduce the held-out comparison"
        )
    rng = np.random.default_rng(23)
    differences = []
    for _ in range(20):
        check()
        idx = rng.integers(0, n, size=(100, n))
        counts = np.bincount(
            (idx + n * np.arange(100)[:, None]).ravel(), minlength=100 * n
        ).reshape(100, n)[:, index]
        differences.extend(
            op._boot_spear(observed, y, counts) - op._boot_spear(simple, y, counts)
        )
    if not np.isfinite(differences).all():
        raise ValueError("Undefined paired writer resample")
    base = op._spear(simple, y)
    return {
        "scored": len(y),
        "scoredWriters": n,
        "original": float(rho),
        "plain": float(base),
        "gain": float(rho - base),
        "interval": np.quantile(differences, [0.025, 0.975]).tolist(),
    }


def recalled_story_baseline(week, check):
    import op_topics_extra as op
    from w39_rosters import stories
    from w39_week41_topics import story_panel

    parent = week / "cards/TP141-stories/result.json"
    prior = lane.read(parent)
    test = lane.read(week / "week41/selftests/topics_extra.json")
    require_pin(Path(op.__file__), prior["operatorPin"])
    if not test["passed"] or test["sha256"] != prior["operatorPin"]:
        raise ValueError("Missing original topic operator selftest")
    data, who, ratings, keys = story_panel(week, check)
    full, _, archive, _ = stories(week)
    lengths = {row["id"]: len(row["text"].split()) for row in full}
    words = np.array([lengths[key] for key in keys])
    if len(lengths) != len(full) or len(who) != prior["texts"] or np.any(words < 1):
        raise ValueError("Story lengths or eligibility differ from the source panel")
    plain = writer_means(np.log(words)[:, None], who, np.ones(len(who), bool))
    if len(plain) != prior["people"]:
        raise ValueError("Story writer count differs")
    result = []
    for k in (8, 16):
        rows = comparison(
            data,
            who,
            ratings,
            np.zeros(len(who), int),
            plain,
            k,
            prior["scoreNames"],
            prior["tables"][str(k)]["combined"],
            check,
        )
        result.extend({"topics": k, **r} for r in rows)
    return {
        "parentPin": lane.pin(parent),
        "operatorPin": test["sha256"],
        "intakePin": lane.pin(archive / "receipt.json"),
        "wholeStoryVectorPin": lane.pin(week / "jobs/Q66/done.json"),
        "people": len(plain),
        "texts": len(who),
        "draws": 2000,
        "rows": result,
        "baseline": "Writer mean log words per whole recalled story. The original B story and sentence panels supply loss, change and need marks; no paired whole-story pleasantness and unpleasantness was recorded.",
        "limit": "Most writers contributed one recalled story. Both topic counts are descriptive. The same five writer folds and the same reported Openness scores are used for all comparisons.",
    }


def event_plain_rows(week, ids):
    from w39_event import FEATURES

    raw = week.parent / "rapid-20261127"
    require_pin(
        raw / "registration.json",
        "2aaa9e0fc722a48e40e854b61dddc9b9c2a03828233e2c0fc3175afdcffa7f6a",
    )
    registry = raw / "inputs/inputs.json"
    require_pin(registry, lane.read(raw / "registration.json")["inputManifest"])
    src = registry.parent / "envent.jsonl.gz"
    require_pin(src, lane.read(registry)["files"][src.name])
    lengths = {}
    with gzip.open(src, "rt", encoding="utf8") as f:
        for r in map(json.loads, f):
            if r["id"] in lengths or not r["text"].split():
                raise ValueError("Duplicate or empty event")
            lengths[r["id"]] = np.log(len(r["text"].split()))
    if set(lengths) != set(ids):
        raise ValueError("Length inputs differ from TP141")
    archive = week / "copies/events.npz"
    require_pin(archive, lane.read(archive.with_suffix(".json"))["pin"])
    with np.load(archive, allow_pickle=False) as readings:
        values = readings["B"]
        valence = dict(
            zip(
                readings["id"].tolist(),
                values[:, FEATURES.index("pleasantness")]
                - values[:, FEATURES.index("unpleasantness")],
                strict=True,
            )
        )
    if set(valence) != set(ids):
        raise ValueError("Reader B roster differs from TP141")
    return np.array([[lengths[i], valence[i]] for i in ids]), src


def event_plain_inputs(week, ids, who):
    row_values, src = event_plain_rows(week, ids)
    plain = np.column_stack(
        [
            writer_means(col[:, None], who, np.isfinite(col))[:, 0]
            for col in row_values.T
        ]
    )
    return plain, src, int(np.isfinite(row_values[:, 1]).sum())


def events(week, check):
    import op_topics_extra as op
    from w39_week41_topics import event_panel

    parent = week / "cards/TP141-events/result.json"
    prior = lane.read(parent)
    require_pin(Path(op.__file__), prior["operatorPin"])
    data, who, scores, text_type, names, ids, _ = event_panel(week, check)
    plain, src, valid = event_plain_inputs(week, ids, who)
    rows = comparison(
        data,
        who,
        scores,
        text_type,
        plain,
        16,
        names,
        prior["tables"]["16"]["combined"],
        check,
    )
    return {
        "parentPin": lane.pin(parent),
        "operatorPin": prior["operatorPin"],
        "sourcePin": lane.pin(src),
        "people": len(plain),
        "texts": len(who),
        "validValence": valid,
        "rows": rows,
        "draws": 2000,
        "baseline": "Writer means of log words per event and available reader-B pleasantness minus unpleasantness, using the parent training folds.",
        "limit": "One source and a mixed-length roster. The parent had no registered primary topic count. These estimates are descriptive.",
    }


def negotiation_traits(week, check, kind="tags"):
    """Pair the original trait correlations with length predictions on the same role folds."""
    import op_topics_extra as predictors
    import op_trait_need as traits_op
    from w39_week41_negotiation_traits import panel_inputs

    control = lane.read(week / "week41/selftests/topics_extra.json")
    require_pin(Path(predictors.__file__), control["sha256"])
    if not control["passed"]:
        raise ValueError("Plain prediction operator failed its selftest")
    parent = week / "cards" / f"TP139-negotiation-{kind}" / "result.json"
    observed = lane.read(parent)
    data, who, target, marks, _, _, _, pins = panel_inputs(
        week, check, None if kind == "tags" else kind
    )
    if any(observed[k] != h for k, h in pins.items()) or observed["void"]:
        raise ValueError("Original trait panel differs or was void")
    check()
    source = traits_op.run(
        data["x"],
        who,
        target,
        marks=marks,
        k=16,
        direct=True,
        B=1,
        n_shuffle=0,
        n_perm=1,
        seed=41,
    )
    plain, turn_pin = negotiation_lengths(week, who)
    if len(target) != 2060:
        raise ValueError("Unexpected dialogue-role census")
    rows = trait_comparisons(
        plain, who, target, source, observed, check, report_undefined=kind in ("B", "W")
    )
    return {
        "parentPin": lane.pin(parent),
        "turnPin": turn_pin,
        "sourcePins": pins,
        "controlOperatorPin": control["sha256"],
        "rows": rows,
        "dialogueRoles": len(target),
        "dialogues": 1030,
        "turns": len(who),
        "pairedDraws": 2000,
        "baseline": "The original signed Spearman correlation for each cell is compared with held-out trait predictions from the role’s mean log turn length, using the same five role folds and ridge convention as the other plain comparisons. No paired B valence was saved.",
        "limit": "Descriptive. Bootstraps resample dialogue roles. Unique people across dialogues are unavailable and partners can be in different folds.",
    }


def paired_interval(delta, report_undefined=False):
    """Keep all original draws. An undefined draw withholds the complete-draw interval."""
    finite = np.isfinite(delta)
    if np.isinf(delta).any():
        raise ValueError("Infinite paired bootstrap difference")
    if not finite.all() and not report_undefined:
        raise ValueError("Missing paired bootstrap predictions")
    result = {
        "interval": np.quantile(delta, [0.025, 0.975]).tolist()
        if finite.all()
        else None
    }
    if report_undefined:
        result.update(
            finiteDraws=int(finite.sum()), undefinedDraws=int((~finite).sum())
        )
    return result


def trait_comparisons(
    plain, who, target, source, observed, check, *, report_undefined=False
):
    import op_topics_extra as predictors

    n = len(target)
    group = np.unique(who)
    if not np.array_equal(group, np.arange(n)):
        raise ValueError("Unexpected trait panel census")
    fold = np.empty(n, int)
    fold[group[np.random.default_rng([41, 0]).permutation(n)]] = np.arange(n) % 5
    pred = np.empty_like(target)
    for k in range(5):
        tr, te = fold != k, fold == k
        pred[te] = predictors._fit_predict([plain[tr]], [[plain[te]]], target[tr], 1.0)[
            0
        ]
    draws = np.random.default_rng([41, 2]).integers(0, n, (2000, n))
    counts = np.bincount(
        (draws + n * np.arange(2000)[:, None]).ravel(), minlength=2000 * n
    ).reshape(2000, n)
    rows = []
    for j, trait in enumerate(observed["traits"]):
        y = target[:, j]
        for route in ("topic", "direct"):
            shares = np.asarray(source[route]["shares"], float)
            keep = np.isfinite(shares).all(axis=1) & np.isfinite(y)
            truth = y[keep]
            simple = predictors._spear(pred[keep, j], truth)
            base = predictors._boot_spear(pred[keep, j], truth, counts[:, keep])
            for h, need in enumerate(observed["needs"]):
                check()
                x = shares[keep, h]
                r = predictors._spear(x, truth)
                cell = observed["routes"][route]["release25"][j * 5 + h]
                if (
                    cell["n"] != int(keep.sum())
                    or cell["cell"] != j * 5 + h + 1
                    or not np.isclose(r, cell["estimate"], rtol=0, atol=1e-10)
                ):
                    raise ValueError("Original trait correlation did not reproduce")
                delta = predictors._boot_spear(x, truth, counts[:, keep]) - base
                rows.append(
                    {
                        "route": route,
                        "trait": trait,
                        "need": need,
                        "reading": float(r),
                        "plain": float(simple),
                        "gain": float(r - simple),
                        **paired_interval(delta, report_undefined),
                    }
                )
    return rows


def story_trait_comparisons(week, check):
    import op_topics_extra as predictors
    import op_trait_need as op
    from w39_rosters import marked
    from w39_week41_story_traits import panel

    parent = week / "cards/TP139-stories/result.json"
    original = lane.read(parent)
    for operator, label in ((op, "trait_need"), (predictors, "topics_extra")):
        receipt = lane.read(week / f"week41/selftests/{label}.json")
        require_pin(Path(operator.__file__), receipt["sha256"])
        if not receipt["passed"]:
            raise ValueError("The registered operator selftest failed")
    require_pin(Path(op.__file__), original["operatorPin"])
    x, who, rating, marks, census, ids, _ = panel(week, check, include_alignment=True)
    eligible = set(ids)
    sentences = [r for r in marked(week, check) if r["id"] in eligible]
    if [r["id"] for r in sentences] != ids.tolist() or any(
        original.get(k) != v for k, v in census.items()
    ):
        raise ValueError("Recalled sentence panel changed")
    lengths = np.array([len(r["text"].split()) for r in sentences])
    if np.any(lengths == 0):
        raise ValueError("Missing sentence length")
    plain = writer_means(np.log(lengths)[:, None], who, np.ones(len(who), bool))
    tables = {}
    for role, values in marks.items():
        check()
        reading = op.run(
            x,
            who,
            rating,
            marks=values,
            pairing=(0,),
            k=16,
            direct=True,
            B=1,
            n_shuffle=0,
            n_perm=1,
            seed=41,
        )
        observed = {
            "traits": ["Openness"],
            "needs": ["Competence", "Respect", "Acceptance", "Meaning", "Stress"],
            "routes": {
                route: {"release25": data["cells"]}
                for route, data in original["panels"][role].items()
            },
        }
        tables[role] = trait_comparisons(plain, who, rating, reading, observed, check)
    return {
        "parentPin": lane.pin(parent),
        "people": len(rating),
        "sentences": len(lengths),
        "pairedDraws": 2000,
        "tables": tables,
        "limit": "Reported Openness only. Mean log sentence length uses the original changed recalled sentences. No matching B pleasantness and unpleasantness features were saved. Direct and topic estimates keep their own coverage.",
    }


def event_traits(week, name, check):
    from contextlib import chdir

    import op_topics_extra as predictors
    import op_trait_need as traits_op
    from w39_week41_traits import inputs

    kind = name.rsplit("-", 1)[1]
    parent = week / "cards" / name.removeprefix("TP156-") / "result.json"
    observed = lane.read(parent)
    for operator, label in ((predictors, "topics_extra"), (traits_op, "trait_need")):
        receipt = lane.read(week / f"week41/selftests/{label}.json")
        require_pin(Path(operator.__file__), receipt["sha256"])
        if not receipt["passed"]:
            raise ValueError("Required operator failed its selftest")
    require_pin(Path(traits_op.__file__), observed["operatorPin"])
    with chdir(week.parent.parent):
        x, who, target, marks, census = inputs(week, kind, check)
    if census["sourcePins"] != observed["sourcePins"] or observed["void"]:
        raise ValueError("Original event trait bindings differ")
    carry = week / "copies/carry"
    ids_file = carry / "envent-ids.npy"
    require_pin(ids_file, lane.read(carry / "manifest.json")["files"][ids_file.name])
    ids = np.load(ids_file, allow_pickle=False).tolist()
    plain, src, valid = event_plain_inputs(week, ids, who)
    source = traits_op.run(
        x,
        who,
        target,
        marks=marks,
        k=16,
        direct=True,
        B=1,
        n_shuffle=0,
        n_perm=1,
        seed=41,
    )
    if (
        len(target) != 2379
        or len(who) != len(ids)
        or len(ids) != 6600
        or not np.isfinite(target).all()
    ):
        raise ValueError("Event census or trait coverage differs")
    return {
        "parentPin": lane.pin(parent),
        "operatorPin": observed["operatorPin"],
        "sourcePin": lane.pin(src),
        "people": len(target),
        "texts": len(ids),
        "validValence": valid,
        "pairedDraws": 2000,
        "rows": trait_comparisons(plain, who, target, source, observed, check),
        "baseline": "Writer mean log word count and mean available reader B pleasantness minus unpleasantness. Each prediction uses the original person's held-out fold.",
        "limit": "Descriptive differences from the baseline on recalled events. The direct and topic routes retain their original coverage.",
    }
