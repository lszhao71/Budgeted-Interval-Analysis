"""Integer semantics. A stage has two arms (A, offset), with simultaneous assignment."""

from itertools import combinations


def mv(A, x):
    a, b, c, d = A
    u, v = x
    return a * u + b * v, c * u + d * v


def step(A, b, x):
    p, q = mv(A, x)
    return p + b[0], q + b[1]


def concrete(program):
    states = [(0, 0)]
    for arms in program:
        states = [step(A, b, x) for x in states for A, b in arms]
    return max(x + y for x, y in states)


def transfer(box, arm):
    # Exact coordinate extrema of an affine image of an integer rectangle.
    (a, b, c, d), (u, v) = arm
    x_lo, x_hi, y_lo, y_hi = box
    return (
        min(a * x_lo, a * x_hi) + min(b * y_lo, b * y_hi) + u,
        max(a * x_lo, a * x_hi) + max(b * y_lo, b * y_hi) + u,
        min(c * x_lo, c * x_hi) + min(d * y_lo, d * y_hi) + v,
        max(c * x_lo, c * x_hi) + max(d * y_lo, d * y_hi) + v,
    )


def join(p, q):
    return min(p[0], q[0]), max(p[1], q[1]), min(p[2], q[2]), max(p[3], q[3])


def upper(program, keep=()):
    """Bound x+y, keeping separate histories for the zero-based indices in keep."""
    boxes = [(0, 0, 0, 0)]
    for i, (left, right) in enumerate(program):
        pairs = [(transfer(b, left), transfer(b, right)) for b in boxes]
        boxes = (
            [v for pair in pairs for v in pair]
            if i in keep
            else [join(p, q) for p, q in pairs]
        )
    return max(x_hi + y_hi for _, x_hi, _, y_hi in boxes)


def backward(program):
    """Compute the two-dimensional scores of Algorithm 1 for c = (1, 1).

    On D inputs we rank with the midpoint matrix. The forward pass still
    uses both original maps, so this approximation cannot remove a path.
    """
    w = z = (1, 1)
    score = []
    for (A, d), (B, e) in reversed(program):
        assert tuple(-v for v in e) == tuple(d)
        score.append(
            z[0] * abs(d[0]) + z[1] * abs(d[1]) - abs(w[0] * d[0] + w[1] * d[1])
        )
        assert all((x + y) % 2 == 0 for x, y in zip(A, B))
        a, b, c, f = [(x + y) // 2 for x, y in zip(A, B)]
        w = mv((a, c, b, f), w)
        z = mv((abs(a), abs(c), abs(b), abs(f)), z)
    return score[::-1]


def local(program):
    return [abs(x) + abs(y) - abs(x + y) for (_, (x, y)), _ in program]


def top(scores, k):
    if not 0 <= k <= len(scores):
        raise ValueError("Budget must be between zero and the number of branches")
    # Stable ordering favors the earlier branch on ties.
    ranked = sorted(range(len(scores)), key=lambda i: -scores[i])
    return tuple(sorted(ranked[:k]))


def oracle(program, k):
    return {s: upper(program, s) for s in combinations(range(len(program)), k)}
