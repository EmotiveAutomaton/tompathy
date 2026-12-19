"""TP222-C version 1. Mock-only allocation and aggregate export, no external inputs."""

import json

from w39_dec18b_world import mock


def main():
    goals = [g for g in ("learn", "delegate", "mixed") for _ in range(80)]
    allocation = mock(goals, list(range(len(goals))))
    rows = []
    for goal in sorted(set(goals)):
        for k in range(4):
            n = sum(v == (k, 0.25) and goals[i] == goal for i, v in allocation.items())
            assert n == 20
            rows.append(
                {
                    "purpose": goal,
                    "arm": k,
                    "assignmentProbability": 0.25,
                    "assignedPeople": n,
                    "plannedSessions": 4 * n,
                    "completion": None,
                    "forecastLoss": None,
                    "independentSuccess": None,
                    "voluntaryRetention": None,
                    "violations": None,
                    "unaidedTransfer": None,
                    "dropouts": None,
                }
            )
    print(
        json.dumps(
            {
                "schema": "TP222-C/v1",
                "scope": "generated allocation",
                "reason": "No human outcomes collected",
                "rows": rows,
            },
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
