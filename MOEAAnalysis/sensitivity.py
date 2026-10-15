#!/usr/bin/env python3
"""Reproduce Table 5: how strongly each decision variable drives each objective.

    curl -sLO https://raw.githubusercontent.com/vsosahdz/FHEVPMOP2026/main/ExperimentsMATLAB/Data.csv
    python3 tools/sensitivity.py Data.csv

The result that matters: x5 (MaxPmot) is neither a saturation limit on f2 nor an
influential design variable. Delivered peak power exceeds the nominal rating in
16 per cent of sampled designs, and sweeping the rating across its full range
moves either objective by less than one per cent. Requires pandas and numpy.
"""
import sys
import numpy as np
import pandas as pd

VARS = ["Vbatt", "Qbatt", "Ndiff", "Rwheel", "MaxPmot", "Mass"]


def standardized_betas(d, target):
    X = d[VARS].values
    X = (X - X.mean(0)) / X.std(0)
    A = np.c_[np.ones(len(X)), X]
    beta, *_ = np.linalg.lstsq(A, d[target].values, rcond=None)
    y = d[target].values
    r2 = 1 - ((y - A @ beta) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return beta[1:], r2


def main():
    d = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else "Data.csv")
    print(f"samples: {len(d):,}\n")

    b2, r2_2 = standardized_betas(d, "Pmech")
    _, r2_1 = standardized_betas(d, "Hcons")
    print(f"{'variable':<10}{'rho f1':>10}{'rho f2':>10}{'beta f2':>10}")
    for v, b in zip(VARS, b2):
        print(f"{v:<10}"
              f"{d[v].corr(d.Hcons, method='spearman'):>10.3f}"
              f"{d[v].corr(d.Pmech, method='spearman'):>10.3f}"
              f"{b:>10.3f}")
    print(f"\nlinear model R2:  f2 = {r2_2:.3f}   f1 = {r2_1:.3f}")

    over = d.Pmech > d.MaxPmot
    small = d[d.MaxPmot < 50]
    print(f"\nPmech exceeds MaxPmot: {100 * over.mean():.1f}% of all designs, "
          f"up to {(d.Pmech / d.MaxPmot).max():.2f}x")
    print(f"  among designs rated below 50 kW: {100 * (small.Pmech > small.MaxPmot).mean():.1f}%")
    print(f"  samples within 0.01 kW of their rating: {(abs(d.Pmech - d.MaxPmot) < 0.01).sum()}")

    q = d.groupby(pd.qcut(d.MaxPmot, 5), observed=True)[["Hcons", "Pmech"]].mean()
    print("\nsweeping the rating across its range:")
    print(f"  Hcons {q.Hcons.iloc[0]:.4f} -> {q.Hcons.iloc[-1]:.4f}"
          f"   Pmech {q.Pmech.iloc[0]:.2f} -> {q.Pmech.iloc[-1]:.2f}")


if __name__ == "__main__":
    main()
