import csv
from pathlib import Path

names = {"recent": "Recent", "local": "Local", "back": "Backward"}
for row in csv.DictReader(Path("results/summary.csv").read_text().splitlines()):
    if row["group"] not in "PS" or row["rule"] not in names:
        continue
    print(
        " & ".join(
            [
                row["group"],
                row["k"],
                names[row["rule"]],
                row["hit"],
                row["exact"],
                row["safe10"],
                row["safe25"],
            ]
        )
        + r"\\"
    )
    if row["rule"] == "back" and (row["group"], row["k"]) != ("S", "3"):
        print(r"\midrule")
print(r"\bottomrule")
