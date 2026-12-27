"""Run from repository root. No dependencies outside the Python standard library."""

import csv
import json
import sys
from pathlib import Path
from statistics import mean

from analysis import backward, concrete, local, oracle, top, upper


def evaluate(data):
    rows = []
    for obj in data:
        name, p = obj["id"], obj["program"]
        n = len(p)
        M = concrete(p)
        U = upper(p)
        assert U >= M and upper(p, range(n)) == M
        scores = backward(p)
        single = [U - upper(p, [i]) for i in range(n)]
        if name[0] != "D":
            assert U - M == sum(scores)
        for k in (1, 2, 3):
            bounds = oracle(p, k)
            best = min(bounds.values())
            for keep, b in bounds.items():
                assert b >= M
                if name[0] != "D":
                    assert U - b == sum(scores[i] for i in keep)
            choices = {
                "recent": tuple(range(n - k, n)),
                "local": top(local(p), k),
                "single": top(single, k),
                "back": top(scores, k),
                "oracle": min(bounds, key=bounds.get),
            }
            if name[0] != "D":
                assert bounds[choices["back"]] == best
            for rule, sel in choices.items():
                b = bounds[sel]
                rows.append(
                    dict(
                        id=name,
                        k=k,
                        rule=rule,
                        selected=" ".join(str(i + 1) for i in sel),
                        actual=M,
                        plain=U,
                        bound=b,
                        best=best,
                        excess=b - best,
                        hit=int(b == best),
                        safe10=int(10 * b <= 11 * M),
                        safe25=int(4 * b <= 5 * M),
                        exact=int(b == M),
                        gain=U - b,
                    )
                )
    return rows


def summarize(rows):
    for g in "PSD":
        for k in (1, 2, 3):
            for rule in ("recent", "local", "single", "back", "oracle"):
                sub = [
                    r
                    for r in rows
                    if r["id"][0] == g and r["k"] == k and r["rule"] == rule
                ]
                yield dict(
                    group=g,
                    k=k,
                    rule=rule,
                    n=len(sub),
                    plain25=sum(4 * r["plain"] <= 5 * r["actual"] for r in sub),
                    **{
                        key: sum(r[key] for r in sub)
                        for key in ["hit", "exact", "safe10", "safe25"]
                    },
                    **{
                        key: round(mean(r[key] for r in sub), 4)
                        for key in ["excess", "gain"]
                    },
                    worst=max(r["excess"] for r in sub),
                )


def write(name, rows):
    with open("results/" + name + ".csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O to enable checks.")
    data = [
        json.loads(line)
        for line in Path("data/programs.jsonl").read_text().splitlines()
    ]
    rows = evaluate(data)
    Path("results").mkdir(exist_ok=True)
    write("detail", rows)
    write("summary", list(summarize(rows)))
    print("Checked", len(data), "programs. See results/summary.csv and detail.csv.")
