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


def comparison(data, who, scores, text_type, plain, k, names, saved, check):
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


def event_plain_inputs(week, ids, who):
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
    row_values = np.array([[lengths[i], valence[i]] for i in ids])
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


def negotiation_traits(week, check):
    """Pair the original trait correlations with length predictions on the same role folds."""
    import op_topics_extra as predictors
    import op_trait_need as traits_op
    from w39_week41_negotiation_traits import panel_inputs

    control = lane.read(week / "week41/selftests/topics_extra.json")
    require_pin(Path(predictors.__file__), control["sha256"])
    if not control["passed"]:
        raise ValueError("Plain prediction operator failed its selftest")
    parent = week / "cards/TP139-negotiation-tags/result.json"
    observed = lane.read(parent)
    data, who, target, marks, _, _, _, pins = panel_inputs(week, check)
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
    rows = trait_comparisons(plain, who, target, source, observed, check)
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


def trait_comparisons(plain, who, target, source, observed, check):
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
                if not np.isfinite(delta).all():
                    raise ValueError("Missing paired bootstrap predictions")
                rows.append(
                    {
                        "route": route,
                        "trait": trait,
                        "need": need,
                        "reading": float(r),
                        "plain": float(simple),
                        "gain": float(r - simple),
                        "interval": np.quantile(delta, [0.025, 0.975]).tolist(),
                    }
                )
    return rows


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
