# Machine learning protocol

Binary target is an author-supplied observed bankruptcy outcome for the **year after** the financial reference year. The raw CSV repeats a lifetime company status and is not used as an annual target. See ADR-0001 for linkage/evidence and remaining filing-date limitations. No credit ratings are generated.

## Features and partitions

S1 uses six ratios at t; S3 concatenates t−2…t; S5 concatenates t−4…t. Within each year: current_ratio, quick_ratio, inventory_turnover, roe, roa, debt_to_equity. Names are `<ratio>_t_minus_<lag>`, oldest year first. Average balances need one further opening year. Complete actual consecutive windows only; no missing-value interpolation or forecast values are admitted. Train and inference call the same calculator and feature builder. Preprocessing imputer is persisted defensively but eligible training windows are complete.

Source archive anchor-year partitions are verified: train ends 2014, validation 2015, test 2016–2018. Actual min/max/counts are in each registry manifest. Anonymous companies do not overlap across these partitions; code enforces chronology and disjointness. Older history can precede the assigned partition; it contains only past inputs. One outcome anchor per company prevents treating repeated company labels as independent annual events. Publication dates are unavailable: year-end is a retrospective accounting proxy, not strict point-in-time availability.

## Primary experiment matrix

4 algorithms × S1/S3/S5 × original/SMOTE/weighted = 36 configurations, seed 42. All algorithms within a strategy use exactly the same records and splits. No broad hyperparameter search is performed.

- Logistic Regression: C=1, L2 regularization, max_iter=1000. Linear score and sigmoid; coefficients explain log-odds after scaling/clipping; log-loss objective.
- SVM: C=1, RBF, gamma=scale, no probability=True internal calibration. Uses margin-based raw decision scores. A linear-kernel alternative was considered for computational cost; bounded RBF runs were fast enough on actual eligible data, so the primary matrix uses RBF consistently. No claim of empirically optimized kernel choice.
- Random Forest: 100 Gini trees, depth≤8, min leaf 5, bootstrap and random feature subsets, two CPU workers. Voting/averaging provides nonlinear ensembles. Global impurity importance is not local causal attribution.
- MLP: layers (32,16), ReLU hidden activations, Adam, alpha=.01, learning rate .001, max 200 epochs, training-only early-stopping validation fraction .15, patience 15. No GPU. Its internal random split stays strictly inside training, not final validation/test.

Each pipeline fits median imputation → 0.5%/99.5% winsorization → StandardScaler **on training only**, then optional SMOTE, then classifier. SMOTE uses k≤5 and target minority/majority ratio .5, not synthetic statement reconstruction. Synthetic feature combinations may lack accounting coherence even after input clipping; this limitation is retained. Validation/test are never oversampled. Weighted Logistic Regression/SVM/RF use class_weight=balanced; MLP uses actual classifier sample_weight=balanced supported by pinned sklearn 1.8.0. These weighting methods are not asserted equivalent. Hyperparameters and weighting methods are persisted.

## Selection, calibration and final evaluation

Stratified fixed-seed half of external validation is reserved for sigmoid calibration; the other half selects the best imbalance method per algorithm by raw-score Average Precision. The selected pipeline is frozen. Its calibrator fits a Logistic Regression on its raw margin or logit output using only the reserved calibration half. F1-maximizing threshold is chosen on the selection half; final test is evaluated once using the frozen pipeline/calibrator/threshold. Average Precision drives recommendations; test rankings never retune decisions.

Validation is very small: S1 13, S3 10, S5 8 positives **before halving**. In particular S5 calibrates on only four positives. Recommendation/calibration stability is weak. A small Brier score can reflect the low bankruptcy base rate and must be compared to the majority baseline; it does not establish calibrated Vietnamese probabilities. US train/test base rates differ materially. Score labels and domain caveats remain visible. Method selection on a tiny validation set can be optimistic; no confidence interval or repeated-seed robustness study is claimed.

Metrics: accuracy, positive precision/recall/F1, ROC-AUC, Average Precision, confusion matrix, Brier score, ROC/PR/reliability curves, training and batch inference time, plus a majority-class baseline. `experiments/configurations.json` records all primary validation experiments, warnings, elapsed time and actual weighting. `models/registry.json` records selected configurations, periods, ordered features, target, calibration, metrics, curves, checksums and dependency versions. `experiments/matched_cohort.json` compares all selected models on identical S5-eligible test company/reference pairs, alongside strategy-specific tests. Do not interpret differing-cohort test changes as proof that longer histories help.

Explanations are deterministic local sensitivity: replace one feature at a time with its training median and report calibrated-score change, with ratio/year labels. Contributions are not additive and perturbed vectors may be outside coherent financial histories. LR logit contributions and RF global importance are separately labelled. None proves causality.

Backtesting selects first ten positive and ten negative S5-eligible test companies by anonymous ID, not correctness. All 12 pipelines run on histories cut at the anchor year. They demonstrate existing independent test predictions; they are not a fresh external cohort or verified Vietnamese legal cases. No real company names or legal event dates are invented.
