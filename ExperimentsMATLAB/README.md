# Simulink evaluations

`Data.csv` is the dataset the surrogates are trained on: **40,732 rows**, one per evaluated
configuration, no duplicates.

| column | |
|---|---|
| `Vbatt` | nominal battery voltage, V |
| `Qbatt` | battery capacity, Ah |
| `Ndiff` | differential gear ratio |
| `Rwheel` | wheel radius, m |
| `MaxPmot` | motor rated power, kW |
| `Mass` | vehicle mass, kg, the external parameter λ |
| `Hcons` | hydrogen consumption over the composite cycle, kg |
| `Pmech` | maximum mechanical power delivered, kW |

It holds two sampling designs, distinguishable by the `Mass` column:

- **26,153 rows with mass sampled continuously** over [1600, 2500]. These are the Latin hypercube
  evaluations, and they are the ones present in the raw batches below.
- **14,579 rows on the ten-level λ grid**, 1,653 designs each evaluated at 1600, 1700, … 2500 kg.
  A design recurs up to ten times with everything but `Mass` held fixed. This is the part that lines
  up with the discretization the algorithms optimize over.

`id<N>_part<M>_ind500.txt` are the raw MATLAB batches, 500 evaluations each, same column order and
no header. Rows with `Hcons = Pmech = 0` are configurations that could not complete the cycle and
were discarded: the 72 batches kept here hold 36,000 evaluations, 26,218 of them valid. **`Data.csv`
is the authoritative set**; the batches are the working output it was assembled from.

`ProcessingData.py`, `ReadExperiments.py` and `VisualizeData.py` consolidate and plot them.

The MATLAB/Simulink plant model that produced these numbers is not distributed here.
