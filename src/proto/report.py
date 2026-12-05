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


def _incomplete_beta(a: float, b: float, x: float) -> float:
    """The regularized incomplete beta function I_x(a, b), by its continued fraction (Lentz's method)."""
    from math import exp, lgamma, log

    if x <= 0.0 or x >= 1.0:
        return 0.0 if x <= 0.0 else 1.0
    if x > (a + 1.0) / (a + b + 2.0):  # the fraction converges fast on this side only
        return 1.0 - _incomplete_beta(b, a, 1.0 - x)
    front = exp(lgamma(a + b) - lgamma(a) - lgamma(b) + a * log(x) + b * log(1.0 - x)) / a
    tiny = 1e-300
    c, d = 1.0, 1.0 / max(1.0 - (a + b) * x / (a + 1.0), tiny)
    h = d
    for m in range(1, 300):
        for numerator in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)),
                          -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1.0 / (1.0 + numerator * d if abs(1.0 + numerator * d) > tiny else tiny)
            c = 1.0 + numerator / c if abs(1.0 + numerator / c) > tiny else tiny
            h *= d * c
        if abs(d * c - 1.0) < 1e-12:
            break
    return front * h


def paired_test(a, b) -> tuple[int, float, float, float, float]:
    """A paired comparison of two conditions' values on the same seeds, the pairs with a NaN or None left out: the
    number of pairs, the mean difference a − b, its standard error, Student's t and its two-sided p. With no
    spread, t is infinite (p 0) if the difference is not 0, else 0 (p 1)."""
    a, b = (np.array([np.nan if v is None else v for v in x], dtype=float) for x in (a, b))
    d = (a - b)[~np.isnan(a - b)]
    n = d.size
    if n < 2:
        return n, float(d.mean()) if n else float("nan"), float("nan"), 0.0, 1.0
    mean, se = float(d.mean()), float(d.std(ddof=1) / np.sqrt(n))
    if se == 0.0:
        return (n, mean, se, float("inf"), 0.0) if mean != 0.0 else (n, mean, se, 0.0, 1.0)
    t = mean / se
    return n, mean, se, t, _incomplete_beta((n - 1) / 2.0, 0.5, (n - 1) / (n - 1 + t * t))
