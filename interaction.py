"""Test the interaction identity and the exact search restricted to a prefix."""

import json
from itertools import combinations
from pathlib import Path

from analysis import backward, concrete, oracle, upper
from run import write


def measure(record):
    p = record["program"]
    j = max(i for i, (a, b) in enumerate(p) if a[0] != b[0])
    n = len(p)
    score = [0] * (j + 1) + backward(p[j + 1 :])
    tail = sorted(range(j + 1, n), key=lambda i: -score[i])
    base = upper(p)
    one = oracle(p, 1)
    gain = [base - one[i,] for i in range(n)]
    bounds = {1: one, 2: oracle(p, 2), 3: oracle(p, 3)}
    for (a, b), u in bounds[2].items():
        residual = base - u - gain[a] - gain[b]
        kind = "suffix" if b > j else ("cross" if b == j else "early")
        if kind == "suffix":
            assert residual == 0
        yield (
            "pair",
            dict(
                id=record["id"], j=j + 1, a=a + 1, b=b + 1, kind=kind, residual=residual
            ),
        )
    greedy = ()
    M = concrete(p)
    for k in (1, 2, 3):
        allk = bounds[k]
        best = min(allk.values())
        # Greedy evaluates only the possible single-element extensions.
        options = [tuple(sorted(greedy + (i,))) for i in range(n) if i not in greedy]
        greedy = min(options, key=allk.get)
        subset = []
        for r in range(max(0, k - len(tail)), min(k, j + 1) + 1):
            for pref in combinations(range(j + 1), r):
                subset.append(pref + tuple(sorted(tail[: k - r])))
        assert len(subset) == len(set(subset))
        pruned = min(upper(p, s) for s in subset)
        assert pruned == best
        yield (
            "budget",
            dict(
                id=record["id"],
                j=j + 1,
                k=k,
                full=len(allk),
                reduced=len(subset),
                best=best,
                greedy=allk[greedy],
                greedy_hit=int(allk[greedy] == best),
                greedy_proof=int(4 * allk[greedy] <= 5 * M),
                greedy_set=" ".join(str(t + 1) for t in greedy),
            ),
        )


def run():
    rows = {"pair": [], "budget": []}
    for line in Path("data/programs.jsonl").read_text().splitlines():
        o = json.loads(line)
        if o["id"][0] != "D":
            continue
        for key, r in measure(o):
            rows[key].append(r)
    assert len(rows["pair"]) == 5600 and len(rows["budget"]) == 600
    for key, group in rows.items():
        write(key, group)
    for kind in ("early", "cross", "suffix"):
        v = [r["residual"] for r in rows["pair"] if r["kind"] == kind]
        print(
            kind,
            "total / negative / zero / positive / min / max:",
            len(v),
            sum(x < 0 for x in v),
            v.count(0),
            sum(x > 0 for x in v),
            min(v),
            max(v),
        )
    for k in (1, 2, 3):
        v = [r for r in rows["budget"] if r["k"] == k]
        print(
            k,
            {
                key: sum(r[key] for r in v)
                for key in ("full", "reduced", "greedy_hit", "greedy_proof")
            },
        )
    print(
        "Programs with nonzero interaction:",
        len({r["id"] for r in rows["pair"] if r["residual"]}),
    )


if __name__ == "__main__":
    run()
