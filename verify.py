"""Check the deterministic entries in the paper against regenerated CSVs."""

import csv
from collections import Counter
from pathlib import Path


def read(name):
    with Path("results", name + ".csv").open(newline="") as f:
        return list(csv.DictReader(f))


def verify():
    with Path("data/reference.csv").open(newline="") as f:
        expected = list(csv.DictReader(f))
    assert read("summary") == expected, "The baseline summary differs from the archive."
    print("Verified all 45 baseline summaries.")
    pairs = read("pair")
    budget = read("budget")
    for kind, want in [
        ("early", (212, 1347, 53)),
        ("cross", (63, 630, 107)),
        ("suffix", (0, 3188, 0)),
    ]:
        v = [int(r["residual"]) for r in pairs if r["kind"] == kind]
        assert (sum(i < 0 for i in v), v.count(0), sum(i > 0 for i in v)) == want
    assert len({r["id"] for r in pairs if int(r["residual"])}) == 89
    for k, expected in [
        (1, (1600, 1173, 200)),
        (2, (5600, 3335, 196)),
        (3, (11200, 5955, 191)),
    ]:
        got = tuple(
            sum(int(r[key]) for r in budget if int(r["k"]) == k)
            for key in ["full", "reduced", "greedy_hit"]
        )
        assert got == expected
    print("Verified all interaction counts and prefix search results.")
    counts = Counter(
        (r["id"][0], r["percent"], int(r["minimum"])) for r in read("minimum")
    )
    want = [
        [1, 7, 34, 58, 51, 35, 12, 2, 0],
        [11, 35, 56, 46, 38, 9, 4, 1, 0],
        [45, 52, 53, 33, 14, 1, 2, 0, 0],
        [0, 1, 12, 14, 37, 32, 34, 53, 17],
        [3, 11, 21, 31, 34, 35, 30, 26, 9],
        [17, 21, 31, 35, 34, 22, 27, 12, 1],
    ]
    assert [
        [counts[g, t, k] for k in range(9)] for g in "PS" for t in ("100", "110", "125")
    ] == want
    print("Verified all 54 minimum-budget cells.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Disable Python optimization to run the checks.")
    verify()
