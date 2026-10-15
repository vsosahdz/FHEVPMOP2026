# Surrogate models

Eight trained regressors, two objectives by four model families:

| | hydrogen consumption | mechanical power |
|---|---|---|
| neural network | `model_h_ann.joblib` | `model_mech_ann.joblib` |
| support vector | `model_h_svr.joblib` | `model_mech_svr.joblib` |
| decision tree | `model_h_dtr.joblib` | `model_mech_dtr.joblib` |
| random forest | `model_h_rfr.joblib` | `model_mech_rfr.joblib` |

**The optimization runs load `model_h_ann` and `model_mech_dtr`** — see `MOEA/PMOP.py`. The other
six are kept because the model-selection comparison in the paper is over all four families.

`Surrogate{ANN,SVR,DTR,RFR}.py` train them; `EvaluateSurrogates.py` scores them.

`Data02.csv` is `ExperimentsMATLAB/Data.csv` with eight prediction columns appended, one per model,
which is what the comparison tables are computed from.

Loading the pickles requires **scikit-learn 1.3.x**; see `requirements.txt` in the repository root.
A surrogate call takes about 8 ms against roughly 60 s for the Simulink evaluation it replaces.
