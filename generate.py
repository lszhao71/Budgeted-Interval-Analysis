"""Data are also frozen in data/programs.jsonl for exact replay."""

import json
from random import Random


def samples():
    r = Random(2601)

    def sign():
        return r.choice((-1, 1))

    for j in range(200):
        base = []
        shear = []
        for i in range(8):
            x, y = r.randint(-9, 9), r.randint(-9, 9)
            a, b = sign(), sign()
            perm = (a, 0, 0, b) if r.randrange(2) else (0, a, b, 0)
            D = [0] * 4
            D[r.choice([h for h, v in enumerate(perm) if v == 0])] = sign()
            S = tuple(p + d for p, d in zip(perm, D)) if r.randrange(3) == 0 else perm

            def pair(A):
                return ((A, (x, y)), (A, (-x, -y)))

            base.append(pair(perm))
            shear.append(pair(S))
        stress = shear.copy()
        pos = r.randrange(1, 8)
        (A, b), (_, c) = stress[pos]
        delta = [0] * 4
        delta[r.randrange(4)] = sign()
        stress[pos] = (
            (tuple(v + t for v, t in zip(A, delta)), b),
            (tuple(v - t for v, t in zip(A, delta)), c),
        )
        for group, P in [("P", base), ("S", shear), ("D", stress)]:
            yield dict(id=group + str(j).zfill(3), program=P)


if __name__ == "__main__":
    with open("data/programs.jsonl", "w") as f:
        for row in samples():
            print(json.dumps(row, separators=(",", ":")), file=f)
