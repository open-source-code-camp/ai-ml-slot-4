# Experiment protocol

[Project overview](README.md) · [Development plan](ROADMAP.md) · [Contributor tasks](CONTRIBUTING.md)

**Question.** With the classifier, test records and missing count per column fixed, how does the arrangement of missing inputs change performance? This is a proposed experiment. The settings below are defaults for evaluation, not measured results.

## 1. Fix the evaluation conditions

Use the numeric features of [UCI Dry Bean](https://archive.ics.uci.edu/dataset/602/dry+bean+dataset). Keep the target separate. Before splitting, check for repeated feature rows and keep exact duplicates together. Aim for a reproducible 70/15/15 train, validation and test split, preserving class proportions as closely as possible. Record the actual counts and check that each class is represented.

Fit median imputation, standardisation and logistic regression on training data only. Use validation data to select settings. Freeze the fitted pipeline, feature order, evaluation rows, true labels and thresholds before the final run. Evaluate the unmodified test set first. If this fails, stop and report the baseline error.

The default experiment masks four named features, **Area, Perimeter, MajorAxisLength and MinorAxisLength**. Keep the remaining features available. Some are derived from related measurements, so this experiment represents a partial loss of columns after feature extraction. A complete camera outage is a different scenario.

## 2. Make the comparison fair

Use severity levels of 0%, 5%, 10%, 15%, 20%, 25%, 30% and 40%. For each level, mask the same number of rows in each selected column, rounding the requested count to the nearest whole row. Record the realised rate.

| Pattern | How to construct it |
| --- | --- |
| Independent missing values | Use a separate seeded permutation of the test row IDs for each column. Take the required prefix of each permutation. |
| Block missing values | Use the same seeded permutation and prefix for all four columns. |
| Scaled Gaussian noise | In a separate sweep, add zero-mean noise with standard deviation equal to 0, 0.1, 0.25, 0.5 or 1 times the training standard deviation of each selected feature. Skip constant features. |
| Single-feature dropout | In separate runs, remove one complete selected column’s values while preserving its name and position. Report the F1 change per feature. |

Use the same five seed IDs, 41 through 45, for both missingness patterns. Reuse each permutation at higher severities so the previously masked entries remain masked. For the shared mask, use the first independent column’s permutation. Log the seed, mask type, missing counts and fraction of records with any change. Never edit the original input.

**Why count rows as well as cells?** With four independently masked columns at a realised rate of 0.10 each, the expected proportion of rows affected is `1 − (1 − 0.10)⁴ = 0.3439`. With one shared mask it is 0.10. These experiments match missing cells per column. A separate comparison would be needed to keep the affected-row count fixed.

Treat the noise experiment as a numerical sensitivity check. Independent changes to correlated measurements can produce physically implausible combinations. Do not interpret them as observed sensor failures.

## 3. Score predictions and record failures

For each run, apply the frozen pipeline to the altered copy and retain the original labels. Fit nothing during the sweep.

| Field | Definition |
| --- | --- |
| Macro F1 | Mean class F1 over the fixed class list. Use zero for an undefined class term and flag it. Report the change from baseline. |
| Confident errors | Among predictions with maximum class probability at least 0.90, report mistakes divided by the number meeting that threshold. Show numerator, denominator and coverage. If no predictions qualify, report unavailable. |
| Unsupported probabilities | If probabilities are unavailable, keep label-based metrics and mark confidence diagnostics unavailable. |
| Rejected run | Record the failing stage and a sanitised reason if validation or prediction fails. No silent imputation, dropped rows or replacement score. |
| Repeat variability | Show the median and interquartile range across seeds. This measures sensitivity to the simulated changes, not population uncertainty. |

The fitted pipeline owns preprocessing. To demonstrate rejection handling, evaluate a separately fitted pipeline that does not accept missing inputs. Keep its results and baseline separate from the imputed pipeline.

## 4. Locate a sustained crossing

Use a configurable minimum macro F1, initially 0.85 for illustration. Check the following rule separately for each ordered sweep.

1. If the clean baseline is already below the minimum, report **below target at baseline**.
2. Require all five seeded runs to succeed at a level before using it to confirm a crossing. An incomplete level breaks the sequence. Show how many runs failed.
3. Find the first two consecutive tested levels whose median scores are both strictly below the minimum. If the immediately preceding level passed, report the interval from that last passing level to the first failing level.
4. If the lower bound is missing, report an unresolved interval. If only the final point fails, report an unconfirmed crossing. If none fail, report **no crossing observed in the tested range**. Keep any later recovery visible.

**Illustration only.** If 10% passes and both 15% and 20% fail, the observed crossing lies between 10% and 15%. The 20% point confirms persistence. This is a grid-based rule, not an estimate of the exact failure point.

## 5. Preserve enough evidence to repeat the run

Save a versioned JSON summary with the data source and fingerprint, split seed, pipeline identifier, package versions, selected features, threshold settings, run seeds, observed changes, scores, rejection counts and crossing status. Omit raw records, sensitive identifiers and unfiltered exception text. Derive all charts and exports from that summary.

The first report should show a paired score curve, affected-row counts, confident errors with denominators and a visible failure summary. If the same test results inform further tuning, reserve a fresh untouched set before making final performance claims.
