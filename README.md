# BreaklineML

**If four measurements go missing, does it matter whether they belong to the same record?**

BreaklineML is a proposed Python toolkit for stress-testing tabular classifiers before deployment. It will let developers change the pattern of missing inputs, hold the model and test cases fixed, and see where predictions become unreliable.

**OSCC 2.0 · AI & Machine Learning · Proposal stage**  
This pull request contains the design, experiment plan and contributor tasks. Implementation and benchmark results are still to come.

![Illustrative masks for ten records and four features. Each column loses one value. The first mask affects four records and the second affects one.](assets/thumbnail.png)

A strong score on a clean dataset still leaves a practical gap: knowing how a model reacts when real inputs go missing or fail together. I proposed BreaklineML to test one focused question before deployment—whether scattered and shared missingness at the same per-column rate lead to different failure points, rejected runs, or confident mistakes.

## The first experiment

Imagine a sorting line that uses a camera to measure each bean. Sometimes a single measurement goes missing. Sometimes one failed processing step wipes out four measurements together. Both failures can give the same missing-value rate for every column.

A developer deciding whether the classifier can handle those failures needs to know **which records were affected, whether the pipeline returned predictions, and how often those predictions were confidently wrong**.

For the first benchmark, I propose using the [UCI Dry Bean dataset](https://archive.ics.uci.edu/dataset/602/dry+bean+dataset). It has 13,611 examples, 16 numeric features and seven classes. The outages will be simulated. The original data has no missing values.

| At 10% missing per selected column | Independent masks | Shared mask |
| --- | --- | --- |
| How rows are selected | Draw a separate set for each of four features | Use the same set for all four features |
| Expected share of rows touched | About 34.39% | 10% |
| What the model loses | Often one measurement at a time | All four measurements on the same rows |

The percentages describe the sampling design. The picture shows one possible ten-row example. **Which pattern causes more damage is an open question.** The remaining features and the fitted preprocessing steps can change the answer.

## What a run should tell you

- **Where does performance fall below your limit?** Plot macro F1 at increasing severity, show variation across seeds and mark the first sustained crossing as an interval.
- **Which errors would a confidence filter miss?** For models that return probabilities, show the error rate and sample count among predictions above a chosen confidence threshold.
- **Did the pipeline reject the data?** Count failed runs separately. A run that returns no predictions has no F1 score.

The [experiment protocol](EXPERIMENT.md) defines the comparison, thresholds, failure cases and tests.

## Design

![Proposed workflow. A fitted pipeline, labelled test data and settings feed baseline and stress runs. Predictions and failures are recorded separately in JSON for local reports and an optional React viewer.](assets/architecture.png)

The Python library and command-line interface will run locally on a CPU. The optional React viewer will read saved results, so contributors can work on charts without training a model or running an API.

| Layer | Planned tools |
| --- | --- |
| Local evaluation | Python, NumPy, pandas, scikit-learn, Pydantic and PyYAML |
| Results | Versioned JSON, CSV summaries and a standalone HTML report |
| Optional viewer | React, TypeScript, Vite, Apache ECharts, Tailwind CSS and shadcn/ui |
| Quality checks | pytest, Ruff, Vitest and GitHub Actions |

A local FastAPI service for starting runs is a later option. The first release will work without a server, GPU, hosted model or account.

## Where this fits

[JENGA](https://github.com/schelterlabs/jenga) already studies how input corruptions affect model quality. [Evidently](https://docs.evidentlyai.com/metrics/preset_data_drift) compares data distributions. [SAVAGE](https://arxiv.org/abs/2506.01230) explores damaging structured corruptions.

BreaklineML focuses on a narrower decision. **With the same number of missing values per feature, which failure pattern crosses my chosen limit first?** The proposed report puts the two curves, affected-row counts, confident mistakes and rejected runs together so a reviewer can check the comparison.

## Contribute

Start with the [three-week roadmap](ROADMAP.md) or [pick a contributor task](CONTRIBUTING.md). The first review I would welcome is a counterexample where the two patterns behave differently from what you expected.

**Limits.** The first release will cover labelled numeric classification data. A stress test can expose a weakness under stated conditions. It cannot certify a model for deployment or infer production accuracy from unlabelled drift.

**Credits.** The problem was inspired by the brief *Model reliability under changing data* . The proposed benchmark uses M. Koklu and I. A. Özkan’s [Dry Bean dataset](https://archive.ics.uci.edu/dataset/602/dry+bean+dataset). No data is bundled.  I used OpenAI Codex to help edit the proposal text, refine experiment details, and draft diagrams, and I reviewed and finalised the design and submission myself.

**Licensing.** MIT is proposed for future project code, subject to the camp maintainers’ agreement. Existing repository materials and external datasets retain their own terms.
