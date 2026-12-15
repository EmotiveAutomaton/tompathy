"""Execute the registered, source-bound Round 41 units in the counted CPU lane."""

import word_table_lane as lane


def work(week, name, check):
    out = week / "cards" / name
    out.mkdir(exist_ok=True, parents=True)
    if name in ("TP154-forum-need-agreement", "TP154-turns-need-agreement"):
        from w39_week41_paired_needs import measure

        return measure(week, name.split("-")[1], check)
    if name == "TP156-TP139-stories":
        from w39_week41_plain import story_trait_comparisons

        return story_trait_comparisons(week, check)
    if name == "TP128-blog-topics100":
        from w39_week41_blog_topics import measure

        return measure(week, name, check)
    if name == "TP128-blog-rotations":
        from w39_week41_blog_rotations import measure

        return measure(week, name, check)
    if name in ("TP156-TP121-support", "TP156-TP121-events"):
        from w39_week41_plain import heldout_competence_baseline

        return heldout_competence_baseline(
            week, check, transfer=name.endswith("-events")
        )
    if name in ("TP156-TP117-coso", "TP156-TP117-waves"):
        from w39_week41_plain import saved_topic_forecasts

        return saved_topic_forecasts(week, name, check)
    if name == "TP152-talk-needs-B":
        from w39_week41_public_histories import marked_talk_history

        return marked_talk_history(week, name, check)
    if name in (
        "TP152-talk",
        "TP152-forum",
        "TP159-TP152-talk",
        "TP159-TP152-forum",
        "TP153-TP152-talk",
    ):
        from w39_week41_public_histories import measure

        return measure(week, name, check)
    if name == "TP147-atlases":
        from w39_week41_money import atlases

        return atlases(week, check)
    if name == "TP147-paired":
        from w39_week41_money import paired

        return paired(week, check)
    if name in (
        "TP156-TP139-events-tags",
        "TP156-TP139-events-B",
        "TP156-TP139-events-W",
    ):
        from w39_week41_plain import event_traits

        return event_traits(week, name, check)
    if name in (
        "TP156-TP139-negotiation-tags",
        "TP156-TP139-negotiation-B",
        "TP156-TP139-negotiation-W",
    ):
        from w39_week41_plain import negotiation_traits

        return negotiation_traits(week, check, name.rsplit("-", 1)[1])
    if name == "TP156-TP129-partner":
        from w39_week41_plain import partner_liking

        return partner_liking(week, check)
    if name == "TP156-TP141-stories":
        from w39_week41_plain import recalled_story_baseline

        return recalled_story_baseline(week, check)
    if name in ("TP156-TP141-forum", "TP156-TP141-talk"):
        from w39_week41_plain import public_baseline

        return public_baseline(week, name, check)
    if name in ("TP156-TP141-waves", "TP156-TP141-support"):
        from w39_week41_plain import survey_baselines

        return survey_baselines(week, name, check)
    if name == "TP156-TP141-events":
        from w39_week41_plain import events

        return events(week, check)
    if name == "TP156-TP141-negotiation":
        from w39_week41_plain import negotiation

        return negotiation(week, check)
    if name == "TP157-atlas":
        from w39_week41_atlas import atlas

        return atlas(week, check)
    if name in ("TP151-stranger-shuffles", "TP153-TP151-half0-shuffles"):
        from w39_week41_choice import measure

        return measure(
            week, check, extra_shuffles=True, halves=name.startswith("TP153-")
        )
    if name in ("TP151-own", "TP153-TP151-own"):
        from w39_week41_choice import measure

        return measure(week, check, halves=name == "TP153-TP151-own")
    if name == "TP158-TP135":
        from w39_week41_burst_world import measure

        return measure(week, check)
    if name in ("TP158-TP136", "TP158-TP136-needs-long", "TP158-TP136-needs-W"):
        from w39_week41_setpoint_world import measure

        return measure(week, check, unit=name)
    if name == "TP158-TP140":
        from w39_week41_dyad_world import measure

        return measure(week, check)
    if name in ("TP158-TP139-events", "TP158-TP139-stories", "TP158-TP139-negotiation"):
        from w39_week41_trait_world import measure

        return measure(week, name, check)
    if name.startswith("TP135-") or name == "TP155-TP135-three":
        from w39_week41_bursts import run

        return run(week, name, check)
    if (
        name
        in (
            "TP136-needs",
            "TP136-needs-long",
            "TP136-topics",
            "TP136-tags",
            "TP136-channels",
            "TP154-TP136-needs-W",
            "TP154-TP155-TP136-needs-5",
            "TP154-TP155-TP136-needs-20",
        )
        or name.startswith(("TP155-TP136-", "TP153-TP136-"))
        or name == "TP153-TP154-TP136-needs-W"
    ):
        from w39_week41_setpoint import measure

        return measure(week, name, check)
    if name in ("TP159-TP136-channels", "TP159-TP136-tags"):
        from w39_week41_setpoint_rotation import measure

        return measure(week, check, name.rsplit("-", 1)[1])
    if name in ("TP137-needs", "TP138-forum-marks", "TP154-TP137-needs", "TP154-TP138-forum-marks"):
        from w39_week41_forum_marks import measure

        return measure(week, name, check)
    if name in ("TP158-TP137", "TP158-TP138-forum", "TP158-TP138-talk"):
        from w39_week41_award_worlds import measure

        return measure(week, name, check)
    if name.startswith("TP137-"):
        from w39_week41_awards import measure

        return measure(week, name, check)
    if name.startswith(("TP138-forum-", "TP159-TP138-forum-")):
        from w39_week41_relative import measure

        return measure(week, name, check)
    if name in ("TP138-talk", "TP159-TP138-talk"):
        from w39_week41_talk import measure

        return measure(week, name, check)
    if name == "TP153-TP139-half1-assignment-shuffles":
        from w39_week41_traits import assignment_shuffles

        return assignment_shuffles(week, check)
    if name.startswith("TP153-TP139-events-"):
        from w39_week41_traits import replicate

        return replicate(week, name, check)
    if name == "TP139-negotiation-tags":
        from w39_week41_negotiation_traits import trait_panel

        return trait_panel(week, check)
    if name in ("TP139-negotiation-B", "TP139-negotiation-W"):
        from w39_week41_negotiation_traits import trait_panel

        return trait_panel(week, check, reader=name.rsplit("-", 1)[1])
    if name.startswith("TP139-events-"):
        from w39_week41_traits import measure

        return measure(week, name, check)
    if name == "TP139-stories":
        from w39_week41_story_traits import measure

        return measure(week, check)
    if name in (
        "TP159-TP139-stories-B",
        "TP159-TP139-stories-W",
        "TP159-TP139-stories-tags",
    ):
        from w39_week41_story_traits import rotations

        return rotations(week, name, check)
    if name.startswith("TP159-TP139-events-") or name in (
        "TP159-TP139-negotiation-tags",
        "TP159-TP139-negotiation-B",
        "TP159-TP139-negotiation-W",
    ):
        from w39_week41_trait_rotations import measure

        return measure(week, name, check)
    if name in ("TP140-likeness-reasons", "TP140-likeness-needs"):
        from w39_week41_paired import negotiation

        return negotiation(week, name, check)
    if name in (
        "TP143-contrasts",
        "TP143-contrasts-shuffles",
        "TP143-continued-shuffles",
        "TP153-TP143-fixed-standard",
    ):
        from w39_week41_paired import standards

        return standards(
            week,
            check,
            shuffle_controls=name.endswith("-shuffles"),
            second_batch=name == "TP143-continued-shuffles",
            halves=name == "TP153-TP143-fixed-standard",
        )
    if name.startswith("TP140-"):
        from w39_week41_dyads import measure

        return measure(week, name, check)
    if name in ("TP142-gate", "TP143-gate", "TP144-gate"):
        from w39_week41_agreement import measure

        return measure(week, name, check)
    if name == "TP146-gate":
        from w39_week41_battles import gate

        return gate(week, check)
    if name == "TP146-made":
        from w39_week41_votes import made

        return made(week, check)
    if name == "TP145-list":
        from w39_week41_sources import value_words

        return value_words(week, check)
    if name == "TP145-contrasts":
        from w39_week41_values import measure

        return measure(week, check)
    if name == "TP148-check":
        from w39_week41_sources import belonging

        return belonging(week, check)
    if name in (
        "TP158-TP141-support",
        "TP158-TP141-waves",
        "TP158-TP141-events",
        "TP158-TP141-stories",
        "TP158-TP141-negotiation",
        "TP158-TP141-forum",
        "TP158-TP141-talk",
    ):
        from w39_week41_worlds import measure

        return measure(week, name, check)
    if name in (
        "TP141-support",
        "TP159-TP141-support",
        "TP141-waves",
        "TP155-TP141-waves",
        "TP159-TP141-waves",
        "TP141-events",
        "TP159-TP141-events",
        "TP141-stories",
        "TP159-TP141-stories",
        "TP141-negotiation",
        "TP141-forum",
        "TP159-TP141-forum",
        "TP155-TP141-forum",
        "TP141-talk",
        "TP159-TP141-talk",
        "TP155-TP141-talk",
        "TP159-TP141-negotiation",
        "TP155-TP141-negotiation",
        "TP155-TP141-events",
    ):
        from w39_week41_topics import measure

        return measure(week, name, check)
    if name == "TP149-guess":
        job = week / "jobs/G37"
        done = lane.read(job / "done.json")
        reply = job / "blind-response.json"
        if lane.pin(reply) != done["answerPin"]:
            raise ValueError("G37 answer binding differs")
        return {
            "answerPin": done["answerPin"],
            "model": done["model"],
            "counted": False,
            "response": lane.read(reply)["response"],
            "promptPin": done["promptPin"],
        }
    raise ValueError("Unit does not have a bound implementation: " + name)
