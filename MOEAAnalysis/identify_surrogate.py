#!/usr/bin/env python3
"""Identify which trained surrogate produced the published objective values.

The manuscript said SVR emulated f2; MOEA/PMOP.py loads model_mech_dtr.joblib.
Rather than re-running the optimizer to find out, evaluate the decision vectors
that Table 12 publishes and see which model reproduces its surrogate column.

DTR reproduces five of the seven sampled rows to four decimal places. No other
model reproduces any. ANN reproduces the f1 column to 5e-5 kg.

Note on environment: the tree-based pickles were written before scikit-learn
added DecisionTreeRegressor.monotonic_cst in 1.4, so they fail to load on newer
versions. Use scikit-learn 1.3.x.

    pip install 'scikit-learn==1.3.2' pandas numpy joblib
    python3 tools/identify_surrogate.py <repo-dir> <Data.csv>
"""
import sys
import warnings

import joblib
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

INPUTS = ["Vbatt", "Qbatt", "Ndiff", "Rwheel", "MaxPmot", "Mass"]

# lambda, x1..x5, published f1, published f2 — sampled from Table 12
PUBLISHED = [
    (1600, 349.6421, 39.1082, 2.6776, 0.3799, 149.9975, 0.4822, 45.1784),
    (1600, 399.9948, 38.0461, 9.6747, 0.2904, 126.9844, 0.5166, 78.4686),
    (1600, 399.9948, 99.9988, 9.6747, 0.2904, 126.9781, 0.7698, 78.4686),
    (2000, 360.1631, 39.1142, 2.6215, 0.3799, 149.9937, 0.4852, 47.7806),
    (2000, 399.9948, 39.6141, 9.6756, 0.2834,  74.6865, 0.5202, 81.6773),
    (2500, 367.2579, 40.2049, 2.3694, 0.3799, 149.9975, 0.4859, 50.2030),
    (2500, 399.9943, 40.4718, 9.7011, 0.2812,  40.0001, 0.5198, 86.4837),
]


def main():
    repo, data = sys.argv[1], sys.argv[2]
    d = pd.read_csv(data)
    lo, hi = d[INPUTS].min().values, d[INPUTS].max().values

    X = np.array([[r[1], r[2], r[3], r[4], r[5], r[0]] for r in PUBLISHED])
    Xn = (X - lo) / (hi - lo)
    f1_pub = np.array([r[6] for r in PUBLISHED])
    f2_pub = np.array([r[7] for r in PUBLISHED])

    ann = joblib.load(f"{repo}/Surrogate/model_h_ann.joblib")
    f1 = ann.predict(Xn) * (d.Hcons.max() - d.Hcons.min()) + d.Hcons.min()
    print(f"f1 via ANN: mean abs error {np.abs(f1 - f1_pub).mean():.5f} kg\n")

    print(f"{'model':<8}{'mean err kW':>13}{'exact rows':>12}")
    for name in ["dtr", "svr", "rfr", "ann"]:
        m = joblib.load(f"{repo}/Surrogate/model_mech_{name}.joblib")
        f2 = m.predict(Xn) * (d.Pmech.max() - d.Pmech.min()) + d.Pmech.min()
        err = np.abs(f2 - f2_pub)
        print(f"{name:<8}{err.mean():>13.4f}{(err < 1e-3).sum():>8} / {len(PUBLISHED)}")


if __name__ == "__main__":
    main()
