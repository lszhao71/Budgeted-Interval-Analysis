"""Measure selection and the subsequent pass separately, with common inputs."""

import csv
import json
import platform
import sys
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter_ns

from analysis import backward, top, upper

SIZES = (8, 16, 32, 64, 128, 256)
PATH = Path("data/scale.jsonl")


def generate():
    r = Random(4211)

    def sign():
        return r.choice((-1, 1))

    for trial in range(9):
        batches = {"P": [], "S": []}
        for i in range(max(SIZES)):
            x, y = r.randint(-9, 9), r.randint(-9, 9)
            a, b = sign(), sign()
            A = [a, 0, 0, b] if r.randrange(2) else [0, a, b, 0]
            B = A[:]
            if r.randrange(3) == 0:
                B[r.choice([j for j, t in enumerate(B) if not t])] = sign()
            for g, C in [("P", A), ("S", B)]:
                batches[g].append([[C, [x, y]], [C, [-x, -y]]])
        for g, p in batches.items():
            yield dict(group=g, trial=trial, program=p)


def singleton(p):
    base = upper(p)
    return [base - upper(p, (i,)) for i in range(len(p))]


def measured(fn, repeats):
    start = perf_counter_ns()
    for _ in range(repeats):
        result = fn()
    return result, (perf_counter_ns() - start) / repeats / 1000


def benchmark(inputs):
    for entry in inputs:
        t = entry["trial"]
        for n in SIZES:
            p = entry["program"][:n]

            def choose(method):
                scores = method(p)
                return scores, top(scores, 2)

            row = dict(group=entry["group"], trial=t, n=n)
            methods = [("back", backward, max(4, 2048 // n)), ("single", singleton, 1)]
            if t % 2:
                methods.reverse()
            results = []
            for name, method, reps in methods:
                value, us = measured(lambda: choose(method), reps)
                results.append(value)
                row[name] = round(us, 4)
            assert results[0] == results[1]
            scores, sel = results[0]
            bound, us = measured(lambda: upper(p, sel), max(2, 512 // n))
            assert upper(p) - bound == sum(scores[i] for i in sel)
            row["forward"] = round(us, 4)
            yield row


def write(path, rows):
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def summarize(rows):
    for g in "PS":
        for n in SIZES:
            rs = [r for r in rows if r["group"] == g and int(r["n"]) == n]
            assert len(rs) == 9
            out = dict(group=g, n=n)
            for key in ["back", "single", "forward"]:
                v = sorted(float(r[key]) for r in rs)
                out[key] = median(v)
                out[key + "_q1"] = v[2]
                out[key + "_q3"] = v[6]
            out["ratio"] = round(out["single"] / out["back"], 2)
            yield out


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O")
    if "--generate" in sys.argv:
        PATH.write_text(
            "".join(json.dumps(x, separators=(",", ":")) + "\n" for x in generate())
        )
    cases = [json.loads(x) for x in PATH.read_text().splitlines()]
    if "--verify" in sys.argv:
        rows = list(csv.DictReader(open("data/times.csv")))
        for r in rows:
            for key in ("back", "single", "forward"):
                r[key] = float(r[key])
        assert len(rows) == 108 and all(
            r["back"] > 0 and r["forward"] > 0 and r["single"] > 0 for r in rows
        )
        assert list(summarize(rows)) == [
            {k: (v if k == "group" else float(v)) for k, v in r.items()}
            for r in csv.DictReader(open("data/medians.csv"))
        ]
        print("Verified archived timing summaries.")
        sys.exit(0)
    print(
        platform.python_implementation(),
        platform.python_version(),
        platform.system(),
        platform.machine(),
        flush=True,
    )
    warm = cases[0]["program"][:32]
    for f in (backward, singleton):
        upper(warm, top(f(warm), 2))
    rows = list(benchmark(cases))
    write("results/times.csv", rows)
    write("results/medians.csv", list(summarize(rows)))
    print(
        "Checked score vectors, branch choices and resulting bounds for all 108 inputs."
    )
