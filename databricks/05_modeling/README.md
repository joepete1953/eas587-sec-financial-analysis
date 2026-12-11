# Modeling – experiments and refinement

## What was done and why it is necessary

Rank future going-concern disclosures and compare interpretable and nonlinear models. Refine the selected screen when absolute amounts distort company comparisons.

## Inputs required

`model_table_v4`, pandas, NumPy, scikit-learn and Spark. For 05B, also require `ml_feature_effects_v1`, original model predictions/metrics and the UC1 v1 screening/case outputs from 07A.

## How we did it, what we tried and what the stage produces

## What we wanted to predict
Rank future detected going-concern disclosures over 365 days, not fraud or bankruptcy. The observable, current-negative cohort uses train through 2023-06-30 (40,763 rows, 929 positives), test 2024-07-01 to 2025-09-30 (25,222, 445 positives), a 365-day gap, and seed 42. Fit clipping (1st/99th percentiles), imputation, scaling and missingness handling on train only. Use numeric, note-derived and enriched feature groups; compare Logistic Regression (interpretability), Random Forest (nonlinear interactions), Histogram Gradient Boosting (efficient nonlinear learning), and Isolation Forest (unsupervised baseline). Two company-disjoint LR tests remove test CIKs from training.

### Model configuration

LR uses `max_iter=1000`, balanced classes and standardized features. RF uses 100 trees, depth 10, minimum leaf size 15 and balanced subsample weights. HGB uses 100 iterations, 15 leaf nodes, learning rate 0.08, minimum leaf size 30, L2 regularization 1.0 and balanced sample weights; early stopping is disabled. IF uses 100 trees, 2,048 maximum samples and automatic contamination. The seed is 42. We compared feature sets and algorithms rather than running a broad hyperparameter search.

## Results (temporal test)
| Model | AP | ROC-AUC | Top-5% recall |
|---|---:|---:|---:|
| LR Numeric | .051082 | .819675 | .143820 |
| RF Numeric | .085364 | .862486 | .287640 |
| HGB Numeric | .095084 | .861508 | .269663 |
| HGB Text | .066892 | .784916 | .278652 |
| LR Numeric+Text | .062164 | .837424 | .224719 |
| RF Numeric+Text | .089347 | .871104 | .262921 |
| HGB Numeric+Text | .092467 | .865491 | .296629 |
| IF Numeric | .015931 | .448648 | .049438 |
| LR Enriched | .064250 | .838693 | .240449 |
| HGB Enriched | .087292 | .863468 | .267416 |

Random AP = 445/25,222 = .01764. HGB Numeric gave best AP; RF Numeric+Text best ROC; HGB Numeric+Text best top-5% recall. IF performed below baseline. Text/enrichment did not consistently improve performance. The two company-disjoint tests use 8,772 training filings (602 positives), retain the 25,222-row test cohort, and yield AP 0.0575 (numeric LR) and 0.0602 (enriched LR), with 20.9% top-5% recall in both. Their saved metrics are in `ml_metrics_v1`. AP is ranking quality, not classification accuracy.

## Size-aware refinement
Exact reconstruction of original scores identified extreme contributions from absolute current liabilities in American Airlines and Starbucks. Historical false positives above $1B were 196; 21 positives in these groups were missed. Compare LR Relative (49 features) and LR Asset Normalized (67 features) with original (68). All use identical cohorts and no company-name exclusions.

| Model | AP | ROC | Precision top 5% | Recall top 5% | Large-company FP |
|---|---:|---:|---:|---:|---:|
| Original | .064250 | .838693 | .084786 | .240449 | 196 |
| Relative | .065332 | .799292 | .089540 | .253933 | 12 |
| Asset normalized | .070595 | .812330 | .086371 | .244944 | 7 |

Selected asset-normalized model improves AP over original by about 9.9% and reduces extreme size-driven scores, but ROC-AUC declines and all 21 large-company positives remain missed at top 5%. American Airlines rank 2→2061 and Starbucks 3→4896. Latest outcomes unknown. Reused test cohort makes this exploratory, not independent new validation. Scores are uncalibrated. Selected model: TP 109, FP 1,153, TN 23,624, FN 336.

## Running the modeling notebooks
First run `05A_Original_Experiments.ipynb` (extended notebook Step 7, export index 9). It uses v4 and writes `ml_metrics_v1` (12), `ml_predictions_v1` (257,582), `ml_feature_effects_v1`. Next run Stage 07A to generate the original early-warning tables. Only then run `05B_Size_Aware_Refinement.ipynb`. It uses the diagnostic and corrected complete Step 24E code, creates `ml_size_aware_metrics_v2` (3), `ml_size_aware_size_audit_v2` (15), `ml_size_aware_predictions_v2` (61,168), `ml_size_aware_effects_v2` (116), `uc1_company_screening_v2` (30,584), `uc1_company_cases_v2` (9). The original failed save mode was replaced with guarded append in the corrected script. Do not run against existing destination tables. Final notebook Section 3 and Appendix recalculate 12 temporal metrics and reconstruct three LR score sets. The two company-disjoint metrics are saved but not reconstructed.

Run each stage top to bottom in the isolated build workspace, after installing the analytical dependencies and enabling the build guard. Confirm destination tables are absent. The refinement artifact contains assertions for the saved cohort sizes, selected scores, and case counts; a changed source snapshot can stop it even if the earlier stages run correctly. Investigate differences before proceeding rather than disabling validation. The original extended notebook contains earlier experiments and the failed persistence attempt followed by its corrected save cell; do not rerun the old save attempt. The saved model metrics and prediction checks are also available in the final story notebook without retraining.

[Return to run order](../../RUN_ORDER.md)

## What worked and what did not

HGB Numeric led by AP; additional context did not improve every algorithm. Asset normalization improved AP and lowered large-company false positives; it also reduced ROC-AUC and did not capture the 21 large-company positives in the top 5%. The historical test cohort was reused. The corrected save cell persisted all six new tables.

## Executable artifact and reproduction

[05A_Original_Experiments.ipynb](05A_Original_Experiments.ipynb) and [05B_Size_Aware_Refinement.ipynb](05B_Size_Aware_Refinement.ipynb). Follow the stage-specific run instructions above and the [complete run order](../../RUN_ORDER.md). The original executed notebooks are in [notebooks/](../../notebooks/).

**Where to review the original execution:** [Project_Phase3_Extended.ipynb](../../notebooks/Project_Phase3_Extended.ipynb) — Step 7 and Steps 24C–24E-FIX, cells 9 and 29–32. The original files contain their saved outputs; the extracted build notebooks are not a second executed run.
