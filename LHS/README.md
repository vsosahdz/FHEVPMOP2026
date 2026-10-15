# Latin hypercube designs

Twenty-eight sample sets, 100 to 100,000 points: 100 through 1,000 in steps of 100, then 1,000
through 10,000 in steps of 1,000, then 10,000 through 100,000 in steps of 10,000.

Each file is comma separated, no header, six columns in [0, 1]: the five design variables followed
by vehicle mass. Denormalize against the ranges in `ExperimentsMATLAB/Data.csv`.

These sets back the sample-size study. Mixture discrepancy was computed across them to choose how
many Simulink evaluations the surrogate training set needed; the chosen design is the one that
produced `Data.csv`.
