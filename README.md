# P-IMIA — code and data for the FCHEV energy economy PMOP

<https://github.com/vsosahdz/FHEVPMOP2026>

Research artifact for:

> Sánchez Spínola, L. F., Pescador Rojas, M., Manoatl López, E., Sosa Hernández, V. A.
> *Island-based multi-indicator optimization of fuel-cell hybrid electric vehicle energy economy under variable vehicle mass.*
> Applied Soft Computing (submitted).

---

## What is here

```
MOEA/               algorithms: P-IMIA, IMIA, SMS-EMOA, MOEA/D, NSGA-III
  PIMIA.py            the proposed algorithm
  RunPIMIA.py         experiment runner, six experiments per invocation
  run_one.py          single-experiment runner, for parallel execution
  PMOP_PIMIA.py       problem definition; loads the surrogates
  PerformanceIndicators.py, GeneticOperators.py, PMOEA.py

Surrogate/          the emulators that replace the Simulink model in the loop
  model_h_*.joblib     hydrogen consumption: ANN, SVR, DTR, RFR
  model_mech_*.joblib  mechanical power: ANN, SVR, DTR, RFR
  Surrogate*.py        training scripts
  EvaluateSurrogates.py

MOEAAnalysis/       hypervolume, statistics, plotting
  recompute_hypervolume.py   reproduces the published hypervolume table
  sensitivity.py             variable influence on each objective
  identify_surrogate.py      which trained model produced the published values

ExperimentsMATLAB/  Data.csv — the 40,732-sample dataset
MOEARuns/           per-run fronts, final populations and convergence traces for
                    all five algorithms, ten λ discretizations, thirty runs each
LHS/                Latin hypercube sample sets
```

## Environment

```bash
pip install -r requirements.txt
```

scikit-learn must be **1.3.x**. The tree-based surrogate pickles predate 1.4, which added
`DecisionTreeRegressor.monotonic_cst`, and fail to load on newer versions.

## Reproducing the reported hypervolume

**The `_hv_*.txt` convergence files are not the source of the published values.** Their final entries
give roughly 0.328 where the manuscript reports 0.6842. The published numbers come from recomputing a
2-D hypervolume over the fronts in `MOEARuns/<alg>_nds_lambda<L>_exp<NN>.txt`, columns 6 and 7,
against reference point `(1, 0)`.

Column layout of the `_nds_` files, all normalized to [0, 1]:

| column | meaning |
|---|---|
| 0–4 | `x1`–`x5` decision variables |
| 5 | λ, the external parameter |
| 6 | `f1`, hydrogen consumption, minimized |
| 7 | `-f2`, mechanical power negated so both objectives are minimized |

Note that `MOEAAnalysis/PymooHypervolume.py` computes the hypervolume and then discards it, appending
`file[-1, 1]` instead. Do not reuse that path. `MOEAAnalysis/recompute_hypervolume.py` is a
standalone reimplementation that does it correctly.

The thirty P-IMIA runs in `MOEARuns/` were produced in October 2026 by re-executing the algorithm,
and they reproduce the hypervolume table in the paper at every discretization:

| λ | re-run mean | σ | published |
|---|---|---|---|
| λ₀ | 0.6845 | 0.0003 | 0.6844 |
| λ₁ | 0.6836 | 0.0003 | 0.6836 |
| λ₂ | 0.7041 | 0.0004 | 0.7042 |
| λ₃ | 0.7031 | 0.0004 | 0.7033 |
| λ₄ | 0.7156 | 0.0005 | 0.7156 |
| λ₅ | 0.7214 | 0.0007 | 0.7215 |
| λ₆ | 0.7330 | 0.0006 | 0.7330 |
| λ₇ | 0.7464 | 0.0007 | 0.7464 |
| λ₈ | 0.7465 | 0.0006 | 0.7466 |
| λ₉ | 0.7663 | 0.0006 | 0.7662 |

The largest discrepancy is 0.0002, against run-to-run dispersions of 0.0003 to 0.0007.

## Re-running P-IMIA

`run_one.py` runs a single experiment, so thirty can run concurrently:

```bash
cd MOEA
EXP=01 NGEN=500 python run_one.py
```

One experiment is 500 cycles of 1,200 evaluations, 6×10⁵ in total, and takes roughly 11 hours with
ten running at once on a twelve-core machine. Cost per generation grows as the archives fill, so
timing extrapolated from a short run underestimates badly: twenty generations take 75 seconds, which
would predict half an hour for five hundred.

`PIMIA.py` also writes a population snapshot every cycle for every λ, 5,000 files per experiment.
That is debug output; disable it before a full campaign.

## Search space

`MOEA/PMOP.py` sets `xl = [0.4879, 0, 0, 0, 0]`. Denormalized against the dataset range, the `x1`
(nominal battery voltage) lower bound is **249.9 V**. Configurations below that cannot meet the power
demand of the composite driving cycle and were discarded during sampling.

## The plant model

`ExperimentsMATLAB/Data.csv` holds the 40,732 samples evaluated with the MATLAB/Simulink plant model,
which is not distributed here. The surrogates, the optimization and every result in the paper are
reproducible from the data and code in this repository; retraining the surrogates on a different
sampling design is what would require the model itself.

## Use of AI tools

Claude (Anthropic) was used to prepare this repository, validating the code and scripts to ensure
that the code developed by the authors is reproducible.

## Citing

See `CITATION.cff`, and cite the accompanying paper.

## License

MIT — see `LICENSE`.
