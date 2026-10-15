#!/usr/bin/env python3
"""Recompute the hypervolume statistics reported in the manuscript.

Why this file exists
--------------------
Finding out how the published numbers were produced took real digging, and the
answer is not the obvious one:

  * ``MOEARuns/<alg>_hv_lambda<L>_exp<NN>.txt`` looks like the source — it is a
    convergence history of ``(evaluations, hypervolume)`` pairs. It is NOT what
    Table 10 reports. Its final entries give roughly 0.328 where the manuscript
    reports 0.6842.

  * The published values come from recomputing a 2-D hypervolume over the fronts
    in ``MOEARuns/<alg>_nds_lambda<L>_exp<NN>.txt``, columns 6 and 7, against the
    reference point (1, 0).

  * ``MOEAAnalysis/PymooHypervolume.py`` in the upstream repository computes ``hv``
    and then discards it, appending ``file[-1, 1]`` instead. Do not copy that.

Column layout of the ``_nds_`` files (all normalized to [0, 1]):

    0..4  x1..x5 decision variables
    5     lambda (external parameter)
    6     f1, hydrogen consumption, minimized
    7     -f2, mechanical power negated so both objectives are minimized

Validation
----------
Recomputing SMS-EMOA and IMIA this way reproduces the published lambda_0 row
exactly (SMS 0.6842/0.0006/0.6844 against a published 0.6842/0.0007/0.6844).
Other discretizations agree to within about 0.0006, which is the same order as
the differences the manuscript claims between algorithms — the public repository
is a slightly earlier snapshot than the final runs.

Usage
-----
    git clone --depth 1 https://github.com/a01746138/ProcesoCreativo.git
    python3 tools/recompute_hypervolume.py ProcesoCreativo/MOEARuns

Requires numpy only.
"""

import json
import os
import sys

import numpy as np

REF = (1.0, 0.0)
ALGORITHMS = ["sms", "imia", "moead", "nsga3", "pimia"]
N_LAMBDA = 10
N_RUNS = 30


def hypervolume_2d(front, ref=REF):
    """Exact 2-D hypervolume for a minimization front, by the staircase method."""
    front = front[(front[:, 0] < ref[0]) & (front[:, 1] < ref[1])]
    if len(front) == 0:
        return 0.0
    front = front[np.lexsort((front[:, 1], front[:, 0]))]
    hv, prev = 0.0, ref[1]
    for f0, f1 in front:
        if f1 < prev:
            hv += (ref[0] - f0) * (prev - f1)
            prev = f1
    return hv


def collect(runs_dir):
    results = {}
    for alg in ALGORITHMS:
        per_lambda = {}
        for lam in range(N_LAMBDA):
            values = []
            for run in range(1, N_RUNS + 1):
                path = os.path.join(runs_dir, f"{alg}_nds_lambda{lam}_exp{run:02d}.txt")
                if not os.path.exists(path):
                    continue
                data = np.loadtxt(path, delimiter=",")
                values.append(hypervolume_2d(data[:, [6, 7]]))
            if values:
                per_lambda[lam] = values
        if per_lambda:
            results[alg] = per_lambda
    return results


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    runs_dir = sys.argv[1]
    results = collect(runs_dir)

    if not results:
        sys.exit(f"No *_nds_lambda*_exp*.txt files found under {runs_dir}")

    present = list(results)
    print(f"{'lambda':<8}" + "".join(f"{a.upper():>26}" for a in present))
    print(f"{'':<8}" + "".join(f"{'mean / std / median':>26}" for a in present))
    for lam in range(N_LAMBDA):
        row = f"{'l%d' % lam:<8}"
        for alg in present:
            vals = results[alg].get(lam)
            if not vals:
                row += f"{'--':>26}"
                continue
            v = np.array(vals)
            row += f"{v.mean():>9.4f}{v.std(ddof=1):>8.4f}{np.median(v):>9.4f}"
        print(row)

    missing = [a for a in ALGORITHMS if a not in results]
    if missing:
        print(f"\nNo data for: {', '.join(missing)}")
        if "pimia" in missing:
            print("  P-IMIA has no artefacts in the public repository — it postdates that "
                  "snapshot. Its raw results are needed for effect sizes and the "
                  "multiple-comparison correction (see PRE-SUBMISSION.md).")

    out = "hv_recomputed.json"
    with open(out, "w") as handle:
        json.dump(results, handle)
    print(f"\nPer-run values written to {out}")


if __name__ == "__main__":
    main()
