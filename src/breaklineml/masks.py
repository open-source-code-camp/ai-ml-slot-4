"""Seeded missing-value masks for comparing outage patterns.

Sampling rule (EXPERIMENT.md, section 2):

* The requested count is ``rate * rows``, rounded to the nearest whole row with
  halves rounded up. Every selected column loses exactly that many entries.
* Each column has its own permutation of the row positions, set by the seed and
  the column's place in ``columns``. The mask takes a prefix of it, so a higher
  rate with the same seed keeps every entry that a lower rate had masked.
* ``"independent"`` uses each column's own permutation. ``"shared"`` uses the
  first column's permutation for all of them.

Both patterns therefore remove the same number of cells and differ only in how
many records they touch. Independent draws can still pick the same row more than
once, so their record count varies with the seed.
"""

from __future__ import annotations

from collections.abc import Hashable, Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Literal, get_args

import numpy as np
import pandas as pd
from pandas.api.types import is_bool_dtype, is_numeric_dtype

Pattern = Literal["independent", "shared"]


@dataclass(frozen=True)
class MaskSummary:
    """What a mask changes, in the terms the protocol asks each run to log."""

    pattern: Pattern
    seed: int
    requested_rate: float
    realised_rate: float
    missing_per_column: int
    cells_masked: int
    records_affected: int
    affected_fraction: float


def make_mask(
    data: pd.DataFrame,
    columns: Sequence[Hashable],
    rate: float,
    *,
    seed: int,
    pattern: Pattern,
) -> tuple[pd.DataFrame, MaskSummary]:
    """Choose which entries of ``columns`` go missing. ``data`` is not changed.

    Returns a Boolean frame with the rows of ``data`` and only the selected
    columns, where ``True`` marks an entry to remove, and a summary of it.
    """
    columns = list(columns)
    _check_inputs(data, columns, rate, pattern)

    rows = len(data)
    count = _rows_to_mask(rate, rows)
    values = np.zeros((rows, len(columns)), dtype=bool)
    for position in range(len(columns)):
        stream = 0 if pattern == "shared" else position
        order = np.random.default_rng([seed, stream]).permutation(rows)
        values[order[:count], position] = True

    affected = int(values.any(axis=1).sum())
    summary = MaskSummary(
        pattern=pattern,
        seed=seed,
        requested_rate=float(rate),
        realised_rate=count / rows,
        missing_per_column=count,
        cells_masked=int(values.sum()),
        records_affected=affected,
        affected_fraction=affected / rows,
    )
    return pd.DataFrame(values, index=data.index, columns=columns), summary


def apply_mask(data: pd.DataFrame, mask: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of ``data`` with the masked entries set to NaN.

    Row order and every column outside the mask, labels included, stay as they
    were.
    """
    if not mask.index.equals(data.index):
        raise ValueError("mask and data must have the same rows in the same order")
    result = data.copy()
    for position, column in enumerate(mask.columns):
        hidden = mask.iloc[:, position].to_numpy()
        if hidden.any():
            values = data[column].to_numpy(dtype=float, copy=True)
            values[hidden] = np.nan
            result[column] = values
    return result


def _rows_to_mask(rate: float, rows: int) -> int:
    # Decimal(str(...)) keeps the rate as written: 0.29 * 50 is 14.499... in
    # binary floating point and would round down instead of up.
    exact = Decimal(str(float(rate))) * rows
    return int(exact.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def _check_inputs(
    data: pd.DataFrame, columns: list[Hashable], rate: float, pattern: str
) -> None:
    if pattern not in get_args(Pattern):
        raise ValueError(f"pattern must be one of {get_args(Pattern)}, got {pattern!r}")
    if not 0 <= rate <= 1:  # also rejects NaN
        raise ValueError(f"rate must be between 0 and 1, got {rate!r}")
    if data.empty:
        raise ValueError("data has no rows to mask")
    if not columns:
        raise ValueError("select at least one column to mask")
    if len(set(columns)) != len(columns):
        raise ValueError("columns must not repeat")
    if not data.columns.is_unique:
        raise ValueError("data has repeated column names")
    unknown = [column for column in columns if column not in data.columns]
    if unknown:
        raise ValueError(f"columns not in data: {unknown}")
    for column in columns:
        if not is_numeric_dtype(data[column]) or is_bool_dtype(data[column]):
            raise ValueError(f"column {column!r} is not numeric")
        if data[column].isna().any():
            raise ValueError(f"column {column!r} already has missing values")
