"""Generate the archived timing table and log-scale plot for the manuscript."""

import csv
from math import log10

rows = {(r["group"], int(r["n"])): r for r in csv.DictReader(open("data/medians.csv"))}
sizes = sorted({n for g, n in rows})
with open("paper/times.tex", "w") as out:
    for n in sizes:
        vals = [
            float(rows[g, n][name]) / 1000
            for g in "PS"
            for name in ("back", "single", "forward")
        ]
        print(" & ".join([str(n)] + [format(v, ".3f") for v in vals]) + r"\\", file=out)
    print(r"\bottomrule", file=out)
with open("paper/points.tex", "w") as out:
    for name, color, style, lab in [
        ("single", "loss", "solid", "Singleton"),
        ("forward", "slate", "dashed", "Forward"),
        ("back", "gain", "solid", "Backward"),
    ]:
        y = [log10(float(rows["S", n][name])) - 1 for n in sizes]
        print(
            r"\draw["
            + color
            + ",thick,"
            + style
            + "]"
            + "--".join("(%d,%.5f)" % (i, v) for i, v in enumerate(y))
            + ";",
            file=out,
        )
        for i, v in enumerate(y):
            if name == "single":
                print(
                    r"\fill[loss] (%d,%.5f) ++(-1.5pt,-1.5pt) rectangle ++(3pt,3pt);"
                    % (i, v),
                    file=out,
                )
            else:
                print(r"\fill[%s] (%d,%.5f) circle(1.45pt);" % (color, i, v), file=out)
        print(r"\node[right,%s] at (5,%.5f){%s};" % (color, y[-1], lab), file=out)
