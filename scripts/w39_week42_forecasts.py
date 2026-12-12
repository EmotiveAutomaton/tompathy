"""Recover Round 41 forecasts, their original folds and the two Round 42 plain features."""

from pathlib import Path

import numpy as np
import word_table_lane as lane
from rapid_gpu import require_pin
from w39_event import FEATURES
from w39_week41_plain import comparison
from w39_week41_topics import writer_means
from w39_week42_lead import answer_panel

PRIOR = {
    "talk": ("TP156-TP141-talk",
             "a17db39aed325a717d91394f1b2d44c6e76322615bb8664ba809275bc0937b74"),
    "forum": (
        "TP156-TP141-forum",
        "e18367354a95eef0e592ac262bff92fea6c9889f776b9e6d19c8e5c063630eee",
    ),
    "negotiation": (
        "TP156-TP141-negotiation",
        "28fa30221714e31880b9601b5d60136eed95012295b86952b63b46badbed281c",
    ),
    "stories": (
        "TP156-TP141-stories",
        "63d123096920a0327a013ded1acc3c1a449db7477ced7464a0c156f432b5dd4f",
    ),
    "coso": (
        "TP156-TP117-coso",
        "07fb38169fd501868162ebf72a2f433e9333bb57eee0cfcca784772fe9f47bfd",
    ),
    "events": (
        "TP156-TP141-events",
        "1391b2e410df66dc6c8bb59e4e7ab497db98e5fe2e80e50b5bf362e9f3afd272",
    ),
    "support": (
        "TP156-TP141-support",
        "89a318071585bc0070a912d2b197d06e68db13b4ee3f2fe8c50e1c5472f33179",
    ),
    "waves": (
        "TP156-TP141-waves",
        "c675680c6cef782c39f9b6ac57b429564106f5d9703ec7cdb631cdb0ef3960e6",
    ),
}


def plain_from_rows(who, records, ratings):
    sizes = np.array([len(r["text"].split()) for r in records])
    if np.any(sizes < 1):
        raise ValueError("Unexpected empty original text")
    val = np.full(len(records), np.nan)
    for i, row in enumerate(records):
        v = ratings[row["id"]]
        if v is not None and v[FEATURES.index("pleasantness")] is not None:
            val[i] = (
                v[FEATURES.index("pleasantness")] - v[FEATURES.index("unpleasantness")]
            )
    return np.column_stack(
        (
            writer_means(np.log(sizes)[:, None], who, np.ones(len(who), bool)),
            writer_means(val[:, None], who, np.isfinite(val)),
        )
    )


def talk_plain(first, rest, first_codes, rest_codes, original_who, original_words):
    """Length always uses the full original corpus; only the rating sample changes."""
    records = first + rest
    if list(first_codes) != [r["id"] for r in first] or (
        rest_codes is not None and list(rest_codes) != [r["id"] for r in rest]
    ) or len({r["id"] for r in records}) != len(records):
        raise ValueError("Talk appraisal order or message membership differs")
    keys, groups = np.unique([r["writer"] for r in records], return_inverse=True)
    if (len(original_words) != len(records) or
            not np.array_equal(np.bincount(original_who), np.bincount(groups))):
        raise ValueError("Talk speaker counts differ from the original forecasts")
    lengths = np.log(np.maximum(1, original_words))
    reconstructed = np.log([max(1, len(r["text"].split())) for r in records])
    if not np.allclose(np.bincount(original_who, weights=lengths),
                       np.bincount(groups, weights=reconstructed), rtol=1e-12, atol=1e-10):
        raise ValueError("Talk message lengths do not reproduce the original speaker groups")
    counts = np.bincount(original_who)
    keep = first if rest_codes is None else records
    values = list(first_codes.values()) + ([] if rest_codes is None else list(rest_codes.values()))
    pos, neg = FEATURES.index("pleasantness"), FEATURES.index("unpleasantness")
    signed = np.array([np.nan if v[pos] is None else v[pos] - v[neg] for v in values])
    group = groups[:len(keep)]
    valid = np.isfinite(signed)
    sums = np.bincount(group[valid], weights=signed[valid], minlength=len(keys))
    nvalid = np.bincount(group[valid], minlength=len(keys))
    return np.column_stack((np.bincount(original_who, weights=lengths) / counts,
                            np.divide(sums, nvalid, out=np.full(len(keys), np.nan), where=nvalid > 0)))


def source_data(week, source, check, *, event_inputs=None, talk_inputs=None):
    import op_topics_extra as topics

    early = source == "talk-early"
    source = source.removesuffix("-early")
    n, expected = PRIOR[source]
    prior_path = week / "cards" / n / "result.json"
    require_pin(prior_path, expected)
    baseline = lane.read(prior_path)
    pins = {"baseline": expected}
    parent = week / "cards" / (("TP117-" if source == "coso" else "TP141-") + source)
    require_pin(parent / "result.json", baseline["parentPin"])
    original = lane.read(parent / "result.json")
    pins["parent"] = baseline["parentPin"]
    if source == "coso":
        return coso_data(week, parent, original, baseline, pins, check)
    require_pin(Path(topics.__file__), original["operatorPin"])
    if source == "negotiation":
        from w39_week41_dyads import topic_inputs
        from w39_week42_rosters import all_turns

        data, who, scores, _ = topic_inputs(week, check)
        records = all_turns(week)
        if not np.array_equal([int(row["writer"]) for row in records], who):
            raise ValueError(
                "The negotiation turn order differs from the held-out forecasts"
            )
        ratings, pins["G51"] = answer_panel(week, "G51", 11919)
        plain = plain_from_rows(who, records, ratings)
        types, names, ks = np.zeros(len(who), int), original["scoreNames"], [32]
    elif source == "talk":
        from w39_week41_public_topics import source as public_source
        from w39_week42_rosters import talk

        calibration = week / "week41/verified/35/TP158-TP141-talk.json"
        require_pin(calibration, original["madePin"])
        data, who, scores = public_source(week, source, lane.read(calibration), check)
        first, rest = talk(week, check) if talk_inputs is None else talk_inputs
        first_codes, pins["Q80"] = answer_panel(week, "Q80", 58960)
        rest_codes = None
        if not early:
            rest_codes, pins["Q81"] = answer_panel(week, "Q81", 131408)
        raw = week / "copies/TP108/observed.npz"
        require_pin(raw, lane.read(raw.parent / "inputs.json")["arrayPin"])
        with np.load(raw, allow_pickle=False) as rows:
            people, flags = rows["speaker"], rows["admin"]
            counts, positives = np.bincount(people), np.bincount(people, weights=flags)
            select = ((counts >= 20) & ((positives == counts) | (positives == 0)))[people]
            if not np.array_equal(who, np.unique(people[select], return_inverse=True)[1]):
                raise ValueError("Talk forecast rows differ from original administrator outcomes")
            plain = talk_plain(first, rest, first_codes, rest_codes, who, rows["length"][select])
        pins.update(intake=lane.pin(raw), roster=lane.pin(week / "week42/rosters/talk-full.json"))
        types, names, ks = np.zeros(len(who), int), original["scoreNames"], [32]
    elif source == "forum":
        from w39_week41_public_topics import source as public_source
        from w39_week42_rosters import forum

        calibration = week / "week41/verified/35/TP158-TP141-forum.json"
        require_pin(calibration, original["madePin"])
        data, who, scores = public_source(week, source, lane.read(calibration), check)
        records = forum(week, check)
        if not np.array_equal(np.unique([row["writer"] for row in records], return_inverse=True)[1], who):
            raise ValueError("Forum reply authors differ from the original forecasts")
        intake = week / "cards/TP137-intake"
        raw = intake / "rows.npz"
        require_pin(raw, lane.read(intake / "result.json")["privateTablePin"])
        with np.load(raw, allow_pickle=False) as rows:
            selected = np.bincount(rows["author"])[rows["author"]] >= 5
            if not np.array_equal(rows["words"][selected], [len(row["text"].split()) for row in records]):
                raise ValueError("Forum lengths differ from the original reply order")
        ratings, pins["G52"] = answer_panel(week, "G52", 26282)
        if list(ratings) != [row["id"] for row in records]:
            raise ValueError("Forum appraisals differ from the original reply order")
        plain = plain_from_rows(who, records, ratings)
        pins["intake"] = lane.pin(raw)
        types, names, ks = np.zeros(len(who), int), original["scoreNames"], [32]
    elif source == "events":
        from w39_week41_plain import event_plain_inputs
        from w39_week41_topics import event_panel

        data, who, scores, types, names, ids, _ = (
            event_panel(week, check) if event_inputs is None else event_inputs
        )
        plain, path, _ = event_plain_inputs(week, ids, who)
        require_pin(path, baseline["sourcePin"])
        ks = [16]
    elif source == "stories":
        from w39_rosters import stories
        from w39_week41_topics import story_panel

        data, who, scores, ids = story_panel(week, check)
        full, _, _, _ = stories(week)
        by_id = {r["id"]: r for r in full}
        ratings, pins["G49"] = answer_panel(week, "G49", 2779)
        plain = plain_from_rows(who, [by_id[key] for key in ids], ratings)
        types, names, ks = np.zeros(len(who), int), original["scoreNames"], [8, 16]
    else:
        from scipy.special import expit
        from w39_leg40_topics import source_panel
        from w39_source import SUPPORT, WAVES
        from w39_waves import frozen
        from w39_worry_followup import load_answers

        src = SUPPORT if source == "support" else WAVES
        if source == "support":
            rows, data = frozen(week, src, ("x", "tags"), check)
            _, who = np.unique([r["writer"] for r in rows], return_inverse=True)
            names, types = ["competence", "relatedness"], np.zeros(len(rows), int)
            scores = np.array(
                [[float(r["measures"][key]) for key in names] for r in rows]
            )
            selected = rows
        else:
            rows, data, who, types, scores, names, _ = source_panel(week, src, check)
            data["tags"] = expit(data["tagLogits"])
            selected = [r for r in rows if r["kind"] == "event"]
        directory = week / "jobs/Q41" / src
        require_pin(directory / "done.json", baseline["readerPin"])
        answers = load_answers(directory, selected, "B-features")
        ratings = dict.fromkeys(r["id"] for r in rows)
        ratings.update(zip((r["id"] for r in selected), answers, strict=True))
        plain = plain_from_rows(who, rows, ratings)
        ks = sorted(
            int(k) for k, cell in original["tables"].items() if not cell["void"]
        )
    if len(plain) != baseline.get("people", baseline.get("roles")) or len(
        who
    ) != baseline.get("texts", baseline.get("turns")):
        raise ValueError("Writer or text census differs from Round 41")
    panels = {}
    for k in ks:
        y, folds, forecasts = comparison(
            data,
            who,
            scores,
            types,
            plain,
            k,
            names,
            original["tables"][str(k)]["combined"],
            check,
            retain_forecasts=True,
        )
        for role, pred in forecasts.items():
            rows = {
                r["target"]: r
                for r in baseline["rows"]
                if r["reading"] == role and r.get("topics", k) == k
            }
            panels[f"{role}-{k}"] = (pred, rows)
    main = {"stories": 16, "events": 16}.get(source, 16 if 16 in ks else ks[0])
    return y, folds, plain, list(names), panels, f"both-{main}", pins


def coso_data(week, parent, original, baseline, pins, check):
    from w39_leg40_topics import source_panel
    from w39_source import COSO

    rows, _, who, _, scores, names, _ = source_panel(week, COSO, check)
    ratings, pins["G50"] = answer_panel(week, "G50", 8832)
    plain = plain_from_rows(who, rows, ratings)
    y = np.column_stack(
        [writer_means(col[:, None], who, np.isfinite(col))[:, 0] for col in scores.T]
    )
    n = len(y)
    if (len(who), n) != (baseline["texts"], baseline["people"]) or np.isfinite(y).sum(
        0
    ).tolist() != [1261, 1259, 1260]:
        raise ValueError("CoSoWELL outcome coverage differs from TP117")
    folds = np.empty(n, int)
    folds[np.random.default_rng([23, 0]).permutation(n)] = np.arange(n) % 5
    panels = {}
    for key, pin in baseline["predictions"].items():
        path = parent / "writer-rows" / (key + ".json")
        require_pin(path, pin)
        saved = lane.read(path)
        if (
            saved["ids"] != list(range(n))
            or not np.array_equal(saved["fold"], folds)
            or not np.array_equal(np.bincount(who), saved["n_texts"])
            or original["tables"][key]["result"]["score_names"] != names
        ):
            raise ValueError("CoSoWELL original outcomes or folds differ")
        panels[key] = (
            np.asarray(saved["pred"], float).T,
            {r["target"]: r for r in baseline["rows"] if r["fit"] == key},
        )
    pins["forecasts"] = baseline["predictions"]
    return y, folds, plain, list(names), panels, "both-k32-adjusted", pins
