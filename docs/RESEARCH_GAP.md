# Research Gap and Overlap

Status: **preliminary.** Based on the open-access dataset article (read) and on search-result snippets of related work
(full texts NOT yet read). A systematic literature search is still required before any novelty statement in the paper.

## 1. The dataset article (overlap)
Henrichs, Jox, Schweizer, Krupitzer — *Enabling Adaptive Food Monitoring Through Sampling Rate Adaptation for Efficient,
Reliable Critical Event Detection*, J. Sens. Actuator Netw. 2025, 14(5), 102, DOI 10.3390/jsan14050102 (open access).
- **Same data:** it is the article that uses the Zenodo cold-storage dataset (DOI 10.5281/zenodo.15130001) we use.
- **Different question:** it studies adaptive *sampling-rate* strategies for detecting critical events (retrospective
  evaluation) to save energy/data while keeping detection reliable. It does not propose temperature forecasting, a physical
  thermal model, or residual learning.
- **Shared ingredient:** door actions and movable water-crate sensors create dynamic temperature changes in both works.

## 2. Related work seen via search snippets (to be read and verified)
| Work | What the snippet says | Relation to ColdPulse |
|---|---|---|
| Liu, Guo, Hu, *A Symmetry-Based Hybrid Model of CFD and Machine Learning for Cold Storage Temperature Management*, Symmetry 2025, 17(4), 539 | ML models trained on 200+ CFD simulations to predict temperature distribution in a refrigerated container | Physics simulation + ML, but simulated data and spatial prediction, not forecasting from sensor streams |
| Fallmann, Poks, Kozek (TU Wien), *Hybrid model-based online estimation of air temperature in mobile small-scale cooling chambers* | Grey-box model and Kalman filter with binary door-opening/fan inputs for temperature *estimation* | Door status as a model input is established; estimation, not multi-horizon forecasting with ML residuals |
| arXiv 2001.11086, *Physics-Guided Machine Learning for Scientific Discovery: ... Lake Temperature Profiles* | Describes residual modelling (ML learns the errors of a physics model) as an established approach | **The residual-learning idea itself is not novel.** |
| arXiv 2111.12066, *Physics Informed Neural Networks for Control Oriented Thermal Modeling of Buildings* | PINNs also trained on real-world data from a cold storage unit | Physics-informed alternative (not planned for ColdPulse) |
| *Machine Learning Pipeline for Energy and Environmental Prediction in Cold Storage*, IEEE Access 2024, DOI 10.1109/ACCESS.2024.3482572 (cited in the Symmetry article) | Forecasts energy, temperature and humidity of food cold storage up to a week ahead | Pure data-driven, long horizon |

## 3. Proposed contribution (what we may and may not claim)
Candidate contribution, **to be supported or dropped by our own results**:
1. A reproducible, leakage-controlled benchmark of 5–30 min forecasts on this public dataset, comparing persistence,
   physics-only (Newton cooling), XGBoost-only and physics + XGBoost-residual models.
2. Evaluation that separates door-disturbance periods from steady periods and reports what actually happens at several
   experimental thresholds.
3. Transparent handling of data quality (raw vs. preprocessed, no imputation).

We must **not** claim: a new algorithm (residual learning is established), superiority before measuring it, spoilage/safety
conclusions, or that no related forecasting work exists on this dataset until a systematic search is done.

## 4. Open items
- Systematic search (Google Scholar / Scopus / IEEE Xplore) for forecasting studies that use this dataset or door-disturbed cold storage.
- Read the full texts above and the ACSOS-C data paper (DOI 10.1109/ACSOS-C66519.2025.00033), including how action Start/End times were recorded.
