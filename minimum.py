"""Check the minimum-budget corollary by enumerating all subsets on P and S."""

import json
from pathlib import Path

from analysis import backward, concrete, oracle, upper
from run import write


def evaluate(p, name):
    n = len(p)
    M = concrete(p)
    gains = sorted(backward(p), reverse=True)
    start = upper(p)
    opt = [min(oracle(p, k).values()) for k in range(n + 1)]
    assert all(opt[k] == start - sum(gains[:k]) for k in range(n + 1))
    for percent in (100, 110, 125):
        T = M * percent // 100
        predicted = next(k for k in range(n + 1) if start - sum(gains[:k]) <= T)
        exact = next(k for k, v in enumerate(opt) if v <= T)
        assert predicted == exact
        yield dict(id=name, percent=percent, threshold=T, minimum=exact)


if __name__ == "__main__":
    rows = []
    for line in Path("data/programs.jsonl").read_text().splitlines():
        o = json.loads(line)
        if o["id"][0] in "PS":
            rows.extend(evaluate(o["program"], o["id"]))
    write("minimum", rows)
    for g in "PS":
        for t in (100, 110, 125):
            v = sorted(
                r["minimum"] for r in rows if r["id"][0] == g and r["percent"] == t
            )
            print(g, t, [v.count(k) for k in range(9)], (v[99] + v[100]) / 2)
    assert len(rows) == 1200
    print("Checked 102400 subsets, 3600 optimal bounds and 1200 minimum budgets.")
