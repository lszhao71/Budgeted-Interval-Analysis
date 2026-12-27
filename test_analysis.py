import json
import unittest
from itertools import product
from pathlib import Path

from analysis import backward, concrete, local, oracle, top, transfer, upper


def fixture(name):
    with Path("data/programs.jsonl").open() as f:
        return next(r["program"] for r in map(json.loads, f) if r["id"] == name)


class Checks(unittest.TestCase):
    def test_budget_boundaries(self):
        scores = [3, 5, 5]
        self.assertEqual(top(scores, 0), ())
        self.assertEqual(top(scores, 1), (1,))
        self.assertEqual(top(scores, 3), (0, 1, 2))
        for k in (-1, 4):
            with self.assertRaises(ValueError):
                top(scores, k)

    def test_figure(self):
        P = [
            (((1, 0, 0, 1), (4, 3)), ((1, 0, 0, 1), (-4, -3))),
            (((1, 0, 0, -1), (1, -1)), ((1, 0, 0, -1), (-1, 1))),
        ]
        self.assertEqual([upper(P, s) for s in [(), (0,), (1,), (0, 1)]], [9, 3, 7, 1])
        self.assertEqual(concrete(P), 1)
        self.assertEqual(local(P), [0, 2])
        self.assertEqual(backward(P), [6, 2])

    def test_transfer(self):
        for a, b, c, d in product(range(-2, 3), repeat=4):
            points = [
                (a * x + b * y + 2, c * x + d * y - 1)
                for x in range(-2, 4)
                for y in range(-1, 4)
            ]
            X, Y = zip(*points)
            self.assertEqual(
                transfer((-2, 3, -1, 3), ((a, b, c, d), (2, -1))),
                (min(X), max(X), min(Y), max(Y)),
            )

    def test_interaction(self):
        p = fixture("D005")
        self.assertEqual(
            [upper(p, k) for k in [(), (0,), (1,), (2,), (0, 1), (0, 2)]],
            [227, 173, 201, 213, 155, 115],
        )
        self.assertEqual(min(oracle(p, 2).values()), 115)
        self.assertEqual(concrete(p), 73)

    def test_greedy_reversal(self):
        p = fixture("D016")
        self.assertEqual(
            [upper(p, k) for k in [(), (0,), (1,), (3,), (3, 7), (0, 1)]],
            [110, 110, 110, 98, 92, 82],
        )
        self.assertEqual(min(oracle(p, 2).values()), 82)

    def test_two_mismatches(self):
        from interaction import measure

        p = fixture("D005")
        p[4][0][0][0] += 1
        p[4][1][0][0] -= 1
        rows = list(measure({"id": "custom", "program": p}))
        self.assertEqual([r["j"] for kind, r in rows if kind == "budget"], [5, 5, 5])


if __name__ == "__main__":
    unittest.main()
