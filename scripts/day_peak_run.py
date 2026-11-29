"""Run only TP66's remaining peak and sentence-shuffle cells on the Q30 source."""

import sys

import day_story_order as source

JOB = "TP66-stories"


def measure(check):
    from day_story_thirds import calculate as first
    from day_story_thirds_b import calculate as second

    def guarded():
        check()
        if any(
            (source.host.DAY / p / "STOP").exists() for p in ("archive", "archive-b")
        ):
            raise RuntimeError("Archive queue STOP")

    census, panel = source.prepare(source.host.DAY / "archive-b/jobs/Q30", guarded)
    area = source.host.DAY / (JOB + "-a")
    source.lane.write(area / "census.json", census)
    for name, method in (("build-a.json", first), ("build-b.json", second)):
        guarded()
        source.lane.write(area / name, method(panel, guarded))
    return {
        "Q30": source.SOURCE,
        "scores": 49395,
        "stories": 2779,
        "writers": 2662,
        "files": {
            k: source.lane.pin(area / k)
            for k in ("build-a.json", "build-b.json", "census.json")
        },
    }


if __name__ == "__main__":
    sys.exit(source.main(JOB, measure, __file__))
