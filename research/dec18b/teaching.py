"""One local generated practice task with hidden, parallel numerical checks. No eval."""

import math
import operator
import random
import re
import statistics
from argparse import ArgumentParser
from time import monotonic

OPS = {
    "sum": ("SUM", sum, "Add all the cells."),
    "mean": ("AVERAGE", statistics.mean, "Divide the sum by the count."),
    "minimum": ("MIN", min, "Look for the smallest number."),
    "maximum": ("MAX", max, "Look for the largest number."),
    "positive": (
        "COUNTIF",
        lambda x: sum(i > 0 for i in x),
        "Count only values above zero.",
    ),
    "range": (
        "SPAN",
        lambda x: max(x) - min(x),
        "Subtract the smallest value from the largest.",
    ),
}


def solve(formula, values):
    text = formula.replace(" ", "").upper().removeprefix("=")
    terms = re.fullmatch(
        r'(SUM|MAX|MIN|AVERAGE|COUNTIF)\(A1:A([1-9])(?:,(">0"))?\)(?:([-+/])(MIN|COUNT)\(A1:A([1-9])\))?',
        text,
    )
    if terms is None:
        raise ValueError("Unsupported formula")
    op, n, cond, sign, second, k = terms.groups()
    if bool(cond) != (op == "COUNTIF"):
        raise ValueError("Unsupported condition")
    take = values[: int(n)]
    first = {
        "SUM": sum,
        "MAX": max,
        "MIN": min,
        "AVERAGE": statistics.mean,
        "COUNTIF": lambda a: sum(x > 0 for x in a),
    }[op](take)
    if not sign:
        return first
    other = {"COUNT": len, "MIN": min}[second](values[: int(k)])
    return {"-": operator.sub, "+": operator.add, "/": operator.truediv}[sign](
        first, other
    )


def example(op, variant):
    name, answer, hint = OPS[op]
    r = random.Random("0:teach:" + op + ":" + str(variant))
    size = 6 + variant % 4
    cases = [[r.randint(-20, 20) for i in range(size)] for j in range(6)]
    span = "A1:A" + str(size)
    form = {
        "SPAN": f"=MAX({span})-MIN({span})",
        "COUNTIF": f'=COUNTIF({span},">0")',
    }.get(name, f"={name}({span})")
    return cases, form, hint, answer


def main():
    p = ArgumentParser()
    p.add_argument("--check", action="store_true")
    p.add_argument("--op", choices=OPS, default="mean")
    p.add_argument("--variant", type=int, choices=range(10), default=0)
    p.add_argument(
        "--help-level",
        choices=["formula", "prefix", "hint", "clarify", "unaided"],
        default="hint",
    )
    args = p.parse_args()
    if args.check:
        for op in OPS:
            for j in range(10):
                cases, form, _, answer = example(op, j)
                assert all(math.isclose(solve(form, x), answer(x)) for x in cases)
        print("60 exercises and 300 hidden checks passed.")
        return
    cases, form, hint, answer = example(args.op, args.variant)
    print("Compute the", args.op, "for A1 through A" + str(len(cases[0])), cases[0])
    print(
        {
            "hint": hint,
            "formula": form,
            "prefix": form.split("(")[0] + "(",
            "clarify": "Use all rows, including zeros and negatives. For a count of positives exclude zero.",
            "unaided": "No assistance.",
        }[args.help_level]
    )
    start = monotonic()
    s = input("Enter a formula, or leave blank to decline. ")
    if not s.strip():
        return
    try:
        success = all(math.isclose(solve(s, v), answer(v)) for v in cases)
    except (ValueError, ZeroDivisionError):
        success = False
    print(
        "Passed" if success else "Unverified", round(monotonic() - start, 1), "seconds"
    )


if __name__ == "__main__":
    main()
