"""Constructed joins for the exact feedback and paired-preference census."""

from r47_edits import join


def fixture():
    table = {s: [] for s in ("edit", "edit_quality", "feedback", "preference")}
    for i in range(12):
        p = {"context": [str(i)]}
        task = dict(**p, original_response="A", feedback=["fix"])
        table["edit"].append(dict(**task, edited_response="B"))
        table["edit_quality"].append(
            dict(**task, good_edited_response="B", bad_edited_response="D")
        )
        table["feedback"].append(
            dict(**p, response1="D", feedback1=[], response2="A", feedback2=["fix"])
        )
        for a, b, s in [("B", "A", -2), ("D", "A", 2), ("B", "D", 0)]:
            table["preference"].append(
                dict(
                    **p, response1=a, response2=b, individual_preference=[{"score": s}]
                )
            )
    return table


def result(t):
    return join(t.__getitem__, "fixture", lambda: None)


def test_exact_triad_and_orientation():
    t = fixture()
    r = result(t)
    assert r["complete"] == r["completeContexts"] == 12
    f = r["evidence"]["critique"]
    assert f["adherence"]["estimate"] == 1 and f["preference"]["interval"] == [1, 1]
    assert f["wins"] == 12 and f["ratedPairs"] == 12
    t["preference"][0].update(
        response1="A", response2="B", individual_preference=[{"score": 2}]
    )
    assert r == result(t)


def test_nonpair_or_swapped_feedback_does_not_count():
    t = fixture()
    t["preference"] = t["preference"][1:]
    t["feedback"][1]["feedback2"] = ["different"]
    r = result(t)
    assert r["census"]["bothPresent"] == 12 and r["complete"] == 10
    assert r["evidence"]["all"]["ratedPairs"] == 11
    assert r["evidence"]["critique"]["preference"]["interval"] is None


def test_missing_tie_and_duplicate():
    t = fixture()
    t["edit"].append(t["edit"][2])
    t["preference"][0]["individual_preference"] = [{"score": None}, {"score": 0}]
    r = result(t)
    assert r["census"]["duplicate"] == 1
    p = r["evidence"]["all"]
    assert (
        p["missingVotes"] == p["ties"] == 1
        and p["wins"] == 11
        and p["ratedPairs"] == 12
    )


def test_same_label_twice_and_conflict():
    t = fixture()
    t["edit_quality"][0]["bad_edited_response"] = "B"
    t["edit"].append(dict(t["edit"][1], edited_response="D"))
    r = result(t)
    f = r["evidence"]["all"]
    assert f["conflicting"] == 1 and f["good"] == 11 and f["bad"] == 1
    assert f["losses"] == 1 and r["complete"] == 11
