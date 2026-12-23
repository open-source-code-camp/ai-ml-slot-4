from itertools import pairwise

import numpy as np
import pandas as pd
import pytest

from breaklineml.masks import apply_mask, make_mask

FEATURES = ["area", "perimeter", "major_axis", "minor_axis"]
PATTERNS = ["independent", "shared"]
SEEDS = range(41, 46)  # the five seeds named in EXPERIMENT.md
SEVERITIES = [0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40]


def labelled_records(rows=10):
    """Complete numeric features plus one column that is never selected and a label."""
    data = pd.DataFrame(
        {name: np.arange(rows) + 100 * i for i, name in enumerate(FEATURES)},
        index=[f"bean-{i}" for i in range(rows)],
    )
    data["roundness"] = np.linspace(0.5, 0.9, rows)
    data["label"] = ["SEKER", "BOMBAY"] * (rows // 2)
    return data


@pytest.mark.parametrize("pattern", PATTERNS)
@pytest.mark.parametrize("seed", SEEDS)
def test_ten_percent_of_ten_rows_is_one_entry_per_column(pattern, seed):
    mask, summary = make_mask(
        labelled_records(), FEATURES, 0.10, seed=seed, pattern=pattern
    )

    assert mask.sum().to_dict() == dict.fromkeys(FEATURES, 1)
    assert summary.missing_per_column == 1
    assert summary.cells_masked == 4
    assert summary.realised_rate == pytest.approx(0.10)


@pytest.mark.parametrize("seed", SEEDS)
def test_shared_mask_affects_one_record(seed):
    mask, summary = make_mask(
        labelled_records(), FEATURES, 0.10, seed=seed, pattern="shared"
    )

    assert mask.any(axis=1).sum() == 1
    assert summary.records_affected == 1
    assert summary.affected_fraction == pytest.approx(0.10)


def test_patterns_match_on_cells_but_not_on_records():
    data = labelled_records()
    _, independent = make_mask(data, FEATURES, 0.10, seed=41, pattern="independent")
    _, shared = make_mask(data, FEATURES, 0.10, seed=41, pattern="shared")

    assert independent.cells_masked == shared.cells_masked == 4
    assert independent.records_affected > shared.records_affected


def test_independent_record_rate_is_close_to_the_protocol_figure():
    _, summary = make_mask(
        labelled_records(20_000), FEATURES, 0.10, seed=41, pattern="independent"
    )

    assert summary.affected_fraction == pytest.approx(1 - 0.9**4, abs=0.01)


def test_shared_mask_uses_the_first_independent_column():
    data = labelled_records(100)
    independent, _ = make_mask(data, FEATURES, 0.20, seed=42, pattern="independent")
    shared, _ = make_mask(data, FEATURES, 0.20, seed=42, pattern="shared")

    for name in FEATURES:
        assert shared[name].equals(independent[FEATURES[0]].rename(name))


@pytest.mark.parametrize("pattern", PATTERNS)
def test_seed_reproduces_the_mask(pattern):
    data = labelled_records(100)
    first, first_summary = make_mask(data, FEATURES, 0.25, seed=43, pattern=pattern)
    again, again_summary = make_mask(data, FEATURES, 0.25, seed=43, pattern=pattern)
    other, _ = make_mask(data, FEATURES, 0.25, seed=44, pattern=pattern)

    pd.testing.assert_frame_equal(first, again)
    assert first_summary == again_summary
    assert not first.equals(other)


@pytest.mark.parametrize("pattern", PATTERNS)
def test_higher_severity_keeps_earlier_missing_positions(pattern):
    data = labelled_records(100)
    masks = [
        make_mask(data, FEATURES, rate, seed=45, pattern=pattern)[0]
        for rate in SEVERITIES
    ]

    for lower, higher in pairwise(masks):
        assert (higher | lower).equals(higher)
        assert higher.sum().sum() > lower.sum().sum()


@pytest.mark.parametrize("pattern", PATTERNS)
def test_zero_rate_leaves_the_data_unchanged(pattern):
    data = labelled_records()
    mask, summary = make_mask(data, FEATURES, 0, seed=41, pattern=pattern)

    assert summary.cells_masked == summary.records_affected == 0
    pd.testing.assert_frame_equal(apply_mask(data, mask), data)


@pytest.mark.parametrize("pattern", PATTERNS)
def test_only_masked_entries_change(pattern):
    data = labelled_records()
    original = data.copy(deep=True)
    mask, _ = make_mask(data, FEATURES, 0.30, seed=41, pattern=pattern)
    masked = apply_mask(data, mask)

    pd.testing.assert_frame_equal(data, original)
    assert masked.index.equals(data.index)
    pd.testing.assert_frame_equal(masked[FEATURES].isna(), mask)
    kept = ~mask.to_numpy()
    assert (masked[FEATURES].to_numpy()[kept] == data[FEATURES].to_numpy()[kept]).all()
    untouched = ["roundness", "label"]
    pd.testing.assert_frame_equal(masked[untouched], data[untouched])


@pytest.mark.parametrize(
    ("rows", "rate", "expected"),
    [(10, 0.04, 0), (10, 0.05, 1), (10, 0.25, 3), (50, 0.29, 15), (10, 1, 10)],
)
def test_count_is_rounded_to_the_nearest_row(rows, rate, expected):
    _, summary = make_mask(
        labelled_records(rows), FEATURES, rate, seed=41, pattern="shared"
    )

    assert summary.missing_per_column == expected
    assert summary.requested_rate == rate
    assert summary.realised_rate == expected / rows


@pytest.mark.parametrize("rate", [-0.1, 1.1, float("nan"), float("inf")])
def test_invalid_rate_is_rejected(rate):
    with pytest.raises(ValueError, match="rate must be between 0 and 1"):
        make_mask(labelled_records(), FEATURES, rate, seed=41, pattern="shared")


@pytest.mark.parametrize(
    ("columns", "message"),
    [
        ([], "at least one column"),
        (["area", "area"], "must not repeat"),
        (["area", "weight"], "not in data"),
        (["label"], "not numeric"),
    ],
)
def test_invalid_columns_are_rejected(columns, message):
    with pytest.raises(ValueError, match=message):
        make_mask(labelled_records(), columns, 0.10, seed=41, pattern="shared")


def test_unknown_pattern_is_rejected():
    with pytest.raises(ValueError, match="pattern must be one of"):
        make_mask(labelled_records(), FEATURES, 0.10, seed=41, pattern="block")


def test_existing_missing_values_are_rejected():
    data = labelled_records().astype({"area": float})
    data.loc["bean-3", "area"] = np.nan

    with pytest.raises(ValueError, match="already has missing values"):
        make_mask(data, FEATURES, 0.10, seed=41, pattern="shared")


def test_mask_for_other_rows_is_rejected():
    data = labelled_records()
    mask, _ = make_mask(data, FEATURES, 0.10, seed=41, pattern="shared")

    with pytest.raises(ValueError, match="same rows"):
        apply_mask(data.iloc[::-1], mask)
