# Which Branches Should an Interval Analyzer Keep Separate?

This repository accompanies the paper *Optimal Branch Selection for a Class of Affine Programs*. It contains the English manuscript, both interpreters, 600 short synthetic programs, 108 timing inputs encoded as prefixes of 18 sequences, and the results used in the paper.

## Reproduce the experiment

Clone the [repository](https://github.com/lszhao71/Budgeted-Interval-Analysis) and run the experiment from its root. The [paper](paper/main.pdf) describes the algorithms and evaluation.

    git clone https://github.com/lszhao71/Budgeted-Interval-Analysis.git
    cd Budgeted-Interval-Analysis

    sh reproduce.sh

Requirements are Python 3.9 or later and a POSIX shell. No network access, third-party Python packages, or GPU are needed for the experiment. The script runs six unit tests and the experiments, then updates the CSV files under results/. It checks the original 45 summaries, the pair interaction and prefix search results, and all 54 counts in the minimum-budget table. It also checks the archived timing summaries, then repeats the performance measurements. Timings vary by host and load. Keep Python assertions enabled. A successful run exits with status zero and reports that all 108 timing inputs passed the score and bound checks.

Without a POSIX shell, run these commands from the repository root and compare results/summary.csv against data/reference.csv.

    python -m unittest -v test_analysis
    python run.py
    python interaction.py
    python minimum.py
    python verify.py
    python timing.py --verify
    python timing.py

## Paper

The manuscript uses the ACM acmart class with the sigconf and nonacm options. It uses BibTeX and ACM-Reference-Format for citations. The figures are vector drawings in TikZ.

    cd paper
    tectonic main.tex

Alternatively use latexmk -pdf main.tex with a TeX installation that includes acmart, the ACM bibliography style, and TikZ. The first build may require downloading TeX packages. For Overleaf, upload the contents of paper/ with main.tex at the root.

## Input format and analysis

- data/programs.jsonl contains one JSON object per line, with fields id and program. Each program has eight binary choices. Each arm [[a,b,c,d],[u,v]] simultaneously assigns (ax+by+u,cx+dy+v) to (x,y). Initial values are zero. The objective is an upper bound on x+y. The CSV files number branches from 1.
- Matched P, S, and D programs share offsets. P uses signed permutations. S allows mixing between coordinates. D changes the two matrices at one branch. The D ranking uses their midpoint, but the interpreter always applies the actual matrices.
- generate.py uses seed 2601. Running python3 generate.py overwrites the input file. The reproduction script reads the frozen inputs directly.
- analysis.py implements concrete enumeration, interval transfer, branch selection and exhaustive search. run.py checks all 92 candidate sets per program, concrete maxima, full partitioning, and the gain decomposition for P and S.
- test_analysis.py checks the motivating example, all 625 small matrices on a fixed box, the D005 and D016 counterexamples, budget limits, tie breaking, and a case with two different matrix pairs.

## Results and cross-checks

- results/detail.csv has one row per program, budget, and method. selected lists branch indices. actual is the concrete maximum M. plain is the bound after all joins, bound is the selected bound, and best is the exhaustive optimum at that budget. excess equals bound minus best. gain equals plain minus bound.
- hit indicates an optimal bound. exact, safe10, and safe25 record proofs at thresholds M, floor(1.10 M), and floor(1.25 M). The interpreter uses integer comparisons.
- results/summary.csv aggregates these columns by family, budget, and rule. plain25 counts proofs without partitioning. excess and gain are means. worst is the largest excess. The identifiers recent, local, single, back, and oracle denote Recent, Local, Singleton, Backward, and Exhaustive.
- Figure 2 uses plain25 and safe25 for families P and S. Table 1 uses hit and safe25 for D.
- Figure 3 and Table 2 use data/medians.csv. Run python3 render_times.py to regenerate paper/points.tex and paper/times.tex from the archived data. All raw time fields in CSV files use microseconds. The paper converts them to milliseconds.
- Table 3 uses the D005 counterexample. The tests check the individual and joint bounds on this program.
- Tables 4 and 5 use results/pair.csv and results/budget.csv. Run python3 interaction.py to regenerate them. Prefix search uses only the common suffix for scoring, evaluating its completions with the forward interpreter. Greedy looks up the actual bounds of its candidate extensions in the exhaustive results. This comparison measures precision and candidate counts, not the timing of these two methods.
- Table 6 uses results/summary.csv. Run python3 table.py > paper/counts.tex to regenerate the table body.
- Table 7 uses results/minimum.csv. Run python3 minimum.py to check every subset for each P and S input and compare the minimum budget for each threshold with the sorted-gain formula.

## Timing protocol

The timing script uses the prefixes of length 8, 16, 32, 64, 128, and 256 in data/scale.jsonl. Optional command python3 timing.py --generate overwrites the timing inputs using seed 4211. The default reads the existing inputs. Each prefix uses budget 2. The script checks all scores and selected indices against a separate forward analysis per branch. It reports separate costs for scoring with sorting, and for the final forward pass.

The original data/times.csv and data/medians.csv files stay unchanged. Results of a local repeat go to results/times.csv and results/medians.csv. To verify the paper's archived medians from the recorded trials, run python3 timing.py --verify. The reproduction script invokes both steps. All original runs used CPython 3.9.6 on macOS 27.0 arm64.
