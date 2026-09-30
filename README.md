# P-IMIA — code and data for the FCHEV energy economy PMOP

<https://github.com/vsosahdz/FHEVPMOP2026>

Research artifact for:

> Sánchez Spínola, L. F., Pescador Rojas, M., Manoatl López, E., Sosa Hernández, V. A.
> *Island-based multi-indicator optimization of FCHEV energy economy under variable vehicle mass.*
> Swarm and Evolutionary Computation (submitted).

---

## What is here

```
MOEA/               algorithms — P-IMIA, IMIA, SMS-EMOA, MOEA/D, NSGA-III
  PIMIA.py            the proposed algorithm
  RunPIMIA.py         experiment runner
  PMOP_PIMIA.py       problem definition; loads the surrogates
  PerformanceIndicators.py, GeneticOperators.py, PMOEA.py

Surrogate/          the emulators that replace the Simulink model in the loop
  model_h_*.joblib     hydrogen consumption: ANN, SVR, DTR, RFR
  model_mech_*.joblib  mechanical power: ANN, SVR, DTR, RFR
  Surrogate*.py        training scripts
  EvaluateSurrogates.py

MOEAAnalysis/       hypervolume, statistics, plotting
ExperimentsMATLAB/  Data.csv — the 40,732-sample dataset
MOEARuns/           per-run fronts and convergence traces
LHS/                Latin hypercube sample sets
```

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
`file[-1, 1]` instead. Do not reuse that path.

A standalone reimplementation is provided in `tools/recompute_hypervolume.py`. Recomputing SMS-EMOA
and IMIA this way reproduces the published λ₀ row exactly.

## Search space

`MOEA/PMOP.py` sets `xl = [0.4879, 0, 0, 0, 0]`. Denormalized against the dataset range, the `x1`
(nominal battery voltage) lower bound is **249.9 V**. Configurations below that cannot meet the power
demand of the composite driving cycle and were discarded during sampling.

## Known gaps

- **The MATLAB/Simulink plant model is not included.** `ExperimentsMATLAB/Data.csv` holds its
  outputs — the 40,732 evaluated samples — but not the model that produced them. Reproducing the
  surrogate training data from scratch therefore requires that model.
- Raw per-run results for P-IMIA are not in the original 2023 snapshot; see the repository history
  for when they were added.

## Citing

See `CITATION.cff`, and cite the accompanying paper.

## License

MIT — see `LICENSE`.
