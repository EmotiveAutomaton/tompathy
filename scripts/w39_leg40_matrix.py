"""TP115 and TP116 bind the original ordered TP100 arrays and use the supplied operators."""

from pathlib import Path

import word_table_lane as lane
from day_need import NEEDS
from w39_key_events import agreed_keys, load_panels
from w39_leg40 import write
from w39_leg40_bundle import use_operators


def sketch(labels):
    signs = {
        "SEEKING": [("competence", "up"), ("meaning", "up"), ("ahead",)],
        "PLAY": [("belonging", "up")],
        "CARE": [],
        "LUST": [("respect", "up"), ("ahead",)],
        "SADNESS": [("belonging", "down"), ("meaning", "down"), ("landed",)],
        "RAGE": [("respect", "down"), ("competence", "down"), ("landed",)],
        "FEAR": [("body", "down"), ("ahead",)],
        "SHAME": [("respect", "down"), ("landed",)],
        "DISGUST": [],
        "PRIDE": [("respect", "up"), ("competence", "up"), ("landed",)],
    }
    return {
        ch: [
            ("need", list(NEEDS).index(s[0]), s[1]) if len(s) == 2 else ("timing", s[0])
            for s in signs[ch]
        ]
        for ch in labels
    }


def as_keys(panel):
    return {**panel["keys"], "agreed": agreed_keys(panel["keys"])}


def measure(week, name, check):
    use_operators(week)
    if name == "TP128-blog-plain":
        from w39_leg40_blog_slopes import measure as blog_slopes

        return blog_slopes(week, check)
    if name == "TP128-blog-intake":
        from w39_leg40_blog_features import measure as blog_intake

        return blog_intake(week, check)
    if name == "TP128-direct-spread":
        from w39_leg40_spread import measure as direct_spread

        return direct_spread(week, check)
    if name in ("TP131-story-halves", "TP132-story-atob", "TP132-story-btoa", "TP132-story-sketch",
                "TP132-tag-halves-atob", "TP132-tag-halves-btoa"):
        from w39_leg40_story_controls import measure as story_controls

        return story_controls(week, name, check)
    if name == "TP132-competence":
        from w39_leg40_competence import criterion_shuffles

        return criterion_shuffles(week, check)
    if name in ("TP131-recall-timing", "TP132-recall-timing"):
        from w39_leg40_recall_controls import measure as recall_controls

        return recall_controls(week, name, check)
    if name == "TP120-reader-roster":
        from w39_leg40_reader_roster import measure as reader_roster

        return reader_roster(week, check)
    if name == "TP128-lookahead":
        from w39_leg40_lookahead import measure as lookahead

        return lookahead(week, check)
    if name in ("TP131-tags-events", "TP131-tags-stories", "TP131-tags-reverse", "TP132-sketch"):
        from w39_leg40_matrix_variants import measure as variant

        return variant(week, name, check)
    if name == "TP134-reverse":
        from w39_leg40_reverse import measure as reverse

        return reverse(week, check)
    if name == "TP134-stories":
        from w39_leg40_reverse import stories

        return stories(week, check)
    if name in ("TP132-matrix-events", "TP132-matrix-stories", "TP132-matrix-reverse", "TP132-tags-events", "TP132-tags-stories", "TP132-tags-reverse"):
        from w39_leg40_matrix_shuffles import measure as matrix_shuffles

        return matrix_shuffles(week, check, name)
    if name == "TP131-topics":
        from w39_leg40_sensitivity import measure as sensitivity

        return sensitivity(week, check)
    if name == "TP131-matrix":
        from w39_leg40_sensitivity import matrix_readers

        return matrix_readers(week, check)
    if name.startswith("TP133-"):
        from w39_leg40_topic_atlas import measure as topic_atlas

        return topic_atlas(week, name, check)
    if name in ("TP123-retold-intake", "TP127-intake", "TP126-source"):
        from w39_leg40_sources import inspect_release, talk

        if name == "TP126-source":
            return talk(week, check)
        return inspect_release(week, name, check)
    if name == "TP123-bridge":
        from w39_leg40_timing import bridge

        return bridge(week, check)
    if name == "TP123-timing":
        from w39_leg40_timing_cells import measure as timing_cells

        return timing_cells(week, check)
    if name == "TP123-retell":
        from w39_leg40_retell import measure as retell

        return retell(week, check)
    if name in ("TP125-chat-acceptance", "TP125-chat-loss"):
        from w39_leg40_chat import measure as chat

        return chat(week, name, check)
    if name == "TP126":
        from w39_leg40_standing import measure as standing

        return standing(week, check)
    if name in ("TP129-partner", "TP132-partner"):
        from w39_leg40_partner import measure as partner

        return partner(week, check, shuffle=name == "TP132-partner")
    if name in ("TP127-awards", "TP127-prior"):
        from w39_leg40_awards import measure as awards

        return awards(week, check, name)
    if name == "TP127-primary":
        from w39_leg40_arguments import measure as arguments

        return arguments(week, check)
    if name == "TP127-followup":
        from w39_leg40_award_followup import measure as award_followup

        return award_followup(week, check)
    if name == "TP116-blind":
        from w39_leg40_blind import score

        return score(week, check)
    if name == "TP124-gate":
        from w39_leg40_agreement import gate

        return gate(week, check)
    if name in ("TP120-first", "TP120-rotated") or name.startswith("TP120-timing-"):
        from w39_leg40_slopes import measure as slopes

        return slopes(week, name, check)
    if name == "TP125-forum":
        from w39_leg40_forum import measure as forum

        return forum(week, check)
    if name == "TP121":
        from w39_leg40_competence import measure as competence

        return competence(week, check)
    if name in ("TP122-waves", "TP122-support"):
        from w39_leg40_play import measure as play
        from w39_source import SUPPORT, WAVES

        return play(week, WAVES if name.endswith("-waves") else SUPPORT, check)
    if name in ("TP114-b-events", "TP114-b-stories"):
        from w39_leg40_mask import measure as masked

        return masked(week, name, check)
    if name.startswith(("TP117-", "TP118-", "TP119-")):
        from w39_leg40_topics import measure as topics

        return topics(week, name, check)
    if name not in ("TP115-events", "TP115-stories", "TP116"):
        raise ValueError("No implemented measurement for " + name)
    out = week / "cards" / name
    out.mkdir(exist_ok=True, parents=True)
    story = name.endswith("-stories")
    panels, counts = load_panels(week, story, False, False, check)
    levels = list(range(list(NEEDS).index("none")))
    tables = {}
    controls = {}
    if name.startswith("TP115"):
        import op_factored as op

        source = "stories" if story else "events"
        prev = {
            role: (
                "TP110-TP100-" + ("stories-agreed" if story else "agreed")
                if role == "agreed"
                else "TP100-" + source
            )
            for role in ("B", "W", "agreed")
        }
        ref = {
            role: lane.read(week / "cards" / key / "result.json")["tables"]
            for role, key in prev.items()
        }
        a, b = panels
        for ch in b["labels"]:
            for role, ka in as_keys(a).items():
                check()
                cell = out / "cells" / (role + "-" + ch + ".json")
                if not cell.exists():
                    kb = as_keys(b)[role]
                    result = op.run(
                        a["y"][:, a["labels"].index(ch)],
                        ka,
                        b["y"][:, b["labels"].index(ch)],
                        kb,
                        b["writer"],
                        levels,
                        B=2000,
                        seed=23,
                    )
                    expected = ref[role][role + "/" + ch]["result"]
                    new, prior = result["skill_ADD"], expected["skill_SEVERAL"]
                    passed = (
                        new is not None
                        and prior is not None
                        and round(new, 4) == round(prior, 4)
                        and result["n_fit"] == expected["n_fit"]
                        and result["n_new"] == expected["n_new"]
                    )
                    v = {
                        k: op.verdict(
                            result,
                            k,
                            m=(0.0013 if story else 0.0039)
                            if k == "prod_about_as_well"
                            else None,
                        )
                        for k in (
                            "prod_about_as_well",
                            "free_beats_prod",
                            "free_beats_add",
                            "prod_beats_add",
                        )
                    }
                    write(
                        cell,
                        {
                            "result": result,
                            "verdicts": v,
                            "priorSkill": prior,
                            "positiveControl": passed,
                        },
                    )
                tables[role + "/" + ch] = lane.read(cell)
                controls[role + "/" + ch] = tables[role + "/" + ch]["positiveControl"]
                write(
                    out / "progress.json",
                    {"cells": len(tables), "total": 3 * len(b["labels"])},
                )
        limit = "Two reader-judged timing values cannot establish a slope or a running total. Intervals hold fitted weights fixed."
    else:
        import op_sign_match as op

        for panel, d in zip(("chat", "events"), panels, strict=True):
            labels = d["labels"]
            r = {ch: d["scores"][:, j] for j, ch in enumerate(labels)}
            fixed = sketch(labels)
            positive = {"SEEKING", "PLAY", "CARE", "LUST", "PRIDE"}
            for role, marks in as_keys(d).items():
                check()
                cell = out / "cells" / (panel + "-" + role + ".json")
                if not cell.exists():
                    result = op.run(
                        r,
                        marks,
                        levels,
                        fixed,
                        labels,
                        d["writer"],
                        valence={ch: (1 if ch in positive else -1) for ch in labels},
                        n_shuffle=1000,
                        B=2000,
                        seed=23,
                    )
                    v = {
                        k: op.verdict(result, k)
                        for k in (
                            "sketch_beats_shuffles",
                            "sketch_beats_within_valence",
                        )
                    }
                    care = [
                        x
                        for x in result.get("fits", {})
                        .get("CARE", {})
                        .get("gain_minus_loss", {})
                        .values()
                        if x is not None
                    ]
                    write(
                        cell,
                        {
                            "result": result,
                            "verdicts": v,
                            "careBelowZero": sum(x < 0 for x in care),
                            "careScorable": len(care),
                        },
                    )
                tables[panel + "/" + role] = lane.read(cell)
                write(out / "progress.json", {"cells": len(tables), "total": 6})
        limit = "The sketch compares reader judgments and frozen channel scores. Only the two chat reader results decide its registered verdict."
    write(
        out / "result.json",
        {
            "card": name,
            "counts": counts,
            "tables": tables,
            "controls": controls,
            "checked": all(controls.values()) if controls else None,
            "limit": limit,
            "operatorPin": lane.pin(Path(op.__file__)),
            "source": "Original TP100 ordered arrays; TP116 uses the saved channel probabilities.",
        },
    )
    return 0


if __name__ == "__main__":
    import sys

    from w39_lock import check

    root = Path(sys.argv[1])
    raise SystemExit(measure(root, sys.argv[2], lambda: check(root)))
