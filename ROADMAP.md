# Three-week development plan

[Project overview](README.md) · [Experiment protocol](EXPERIMENT.md) · [Open tasks](CONTRIBUTING.md)

This is the proposed project schedule after slot selection. Official weekly challenge instructions will be handled separately.

## Week 1 · Reproduce one comparison

**Maintainer.** Define the pipeline interface, configuration settings and JSON result format. Set up Python packaging, pytest, Ruff and GitHub Actions. Publish small issues with sample inputs and expected behaviour.

**Contributors.** Prepare the Dry Bean loader, a tiny synthetic test fixture and the two masking strategies. Build a baseline using a fitted scikit-learn pipeline. Record actual missing cells and affected records.

**Done when** a contributor can repeat the two-pattern experiment on a CPU, obtain identical masks for the same seeds and verify that no original rows or labels changed. A rejected input must leave a readable failure record.

## Week 2 · Explain how the model fails

**Maintainer.** Integrate the multi-seed sweep and review edge cases for the crossing rule. Freeze the first JSON schema so the viewer can be developed independently.

**Contributors.** Add confidence diagnostics, scaled noise and one-feature dropout. Compare per-feature score changes. Start the React charts with a clearly marked synthetic fixture.

**Done when** tests cover baseline failure, a temporary dip, two consecutive failures, an incomplete level and a classifier without probability output. Each chart must be traceable to saved values.

## Week 3 · Make the result easy to review

**Maintainer.** Run the full example from a clean environment. Review reproducibility, data attribution and installation instructions. Triage issues and prepare the first release notes.

**Contributors.** Add HTML and CSV exports, finish the optional React viewer and verify that it works with saved JSON. Document how to read the curves and distinguish rejected inputs from incorrect predictions.

**Done when** a reviewer can reproduce a run, inspect the matched comparison and understand the limits from the report alone. The Python package must work without a frontend installation.

## If time gets tight

Protect the two missingness patterns, fixed baseline, repeated runs, confidence diagnostics, failure reporting and JSON output. Defer the optional viewer, extra stress tests and additional exports before compromising the main experiment.

## After the first release

Priorities for discussion include matching the affected-row rate instead of the cell rate, combining noise with missing data, measuring risk when the model abstains, and adding a local FastAPI runner. Production monitoring, automatic retraining, regression and untrusted model uploads are outside the initial scope.
