# Contributing to BreaklineML

[Project overview](README.md) · [Experiment protocol](EXPERIMENT.md) · [Roadmap](ROADMAP.md)

This repository is at the proposal stage. You can review the design now. The tasks below describe planned work after selection. Paths name the proposed modules and there is no installation step yet.

## Choose a task

| Task | Proposed location | Acceptance check |
| --- | --- | --- |
| Beginner · Build a ten-row example | `tests/fixtures/` | Four columns each lose one value. Show one case affecting four rows and one affecting a single row. Include the expected counts. |
| Beginner · Explain a confusing outcome | `docs/examples/` | Write a short example in which the two patterns yield the same score. Explain why a model could ignore the affected features. |
| Beginner · Test confidence reporting | `tests/test_confidence.py` | Given four qualifying predictions and one error, expect 25%. With no qualifying predictions, expect an unavailable result. |
| Intermediate · Generate masks | `src/breaklineml/masks.py` | Match the missing count per column exactly. Repeating a seed reproduces the mask. A higher severity retains all earlier missing positions. |
| Intermediate · Handle rejected input | `src/breaklineml/pipeline.py` | A pipeline that rejects missing inputs records the failing stage and an absent score. An imputed pipeline can still be evaluated. |
| Intermediate · Plot paired runs | `viewer/src/` | Read saved JSON, draw both curves on one scale, show the threshold and leave gaps for rejected runs. Do not call an API. |
| Advanced · Detect sustained crossings | `src/breaklineml/thresholds.py` | Test equality at the limit, a single dip, later recovery, adjacent failures and an incomplete seed set. |
| Advanced · Compare affected-row rates | `experiments/` | Hold the number of affected rows fixed, report the resulting cell counts and explain how the question changes. |

## Example issue for the first week

**Make the missing-value patterns comparable.** Given ten labelled records and four complete numeric features, return a Boolean mask and a summary of how many cells and records change. Keep labels and row order fixed.

- For a 10% rate, each selected column must lose exactly one entry.
- A shared mask must affect one row. With independent draws, several columns can happen to select the same row. Do not require four distinct rows.
- A zero rate must leave the data unchanged. Invalid rates must produce a clear error.
- Include deterministic tests, a short explanation of the sampling rule and one case where the record count differs between patterns.

## Pull request workflow

1. Check the issue list for existing work. Comment on a task with the approach you want to try. Ask about input and output expectations if they are unclear.
2. Fork the repository, create a branch and keep the change focused on that task.
3. Include a small reproducible example and a test for the behaviour you changed. Never commit credentials, private data or untrusted serialized models. Cite external work and check dataset terms.
4. Explain what changed, what you checked and one limitation. Report the seed when changing an experiment. Use synthetic examples for screenshots.
5. Follow the live OSCC instructions for any weekly challenge. Leave the maintainer slot checkbox unchecked on ordinary contributor PRs.

The maintainer will review correctness, reproducibility and readability, coordinate changes to shared interfaces and help resolve overlapping work. If a result is surprising, include it in the discussion. A test that challenges the hypothesis is welcome.
