"""Tables of results: a mean with its standard error over the agents or seeds it averages (CLAUDE.md)."""

import numpy as np


def mean_se(values, digits: int = 2, empty: str = "", fewest: int = 1) -> str:
    """"mean ± standard error" of the values that aren't NaN; `empty` with fewer than `fewest` of them, and
    the mean alone with one."""
    values = np.asarray(values, dtype=float)
    values = values[~np.isnan(values)]
    if values.size < max(fewest, 1):
        return empty
    if values.size == 1:
        return f"{values.mean():.{digits}f}"
    return f"{values.mean():.{digits}f} ± {values.std(ddof=1) / np.sqrt(values.size):.{digits}f}"


def cell(rows: list[dict], key: str, digits: int = 2, empty: str = "", fewest: int = 1) -> str:
    """`mean_se` of one measure over rows of results (one row per seed or agent)."""
    return mean_se([row[key] for row in rows], digits, empty, fewest)
