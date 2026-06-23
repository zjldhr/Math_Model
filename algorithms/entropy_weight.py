"""Entropy Weight Method - 熵权法.

An objective weighting method widely used in the repository's evaluation
models.  Weights are derived from the information entropy of each criterion.
"""

import numpy as np


def entropy_weight(matrix):
    """Compute criterion weights using the entropy method.

    Parameters
    ----------
    matrix : array_like, shape (m, n)
        Decision matrix with *m* alternatives and *n* criteria.
        All values must be non-negative.

    Returns
    -------
    dict with keys:
        weights : ndarray, shape (n,) – entropy-based objective weights
        entropies : ndarray, shape (n,) – information entropy for each criterion
        diversity : ndarray, shape (n,) – diversity (1 - entropy) for each criterion
    """
    M = np.asarray(matrix, dtype=float)
    if M.ndim != 2:
        raise ValueError("matrix must be 2-D")
    m, n = M.shape
    if m < 2:
        raise ValueError("At least 2 alternatives are required")
    if np.any(M < 0):
        raise ValueError("All matrix values must be non-negative")

    # Normalise each column so that values sum to 1
    col_sums = M.sum(axis=0)
    col_sums[col_sums == 0] = 1.0
    P = M / col_sums

    # Compute entropy for each criterion
    # Use convention: 0 * log(0) = 0
    k = 1.0 / np.log(m)
    with np.errstate(divide="ignore", invalid="ignore"):
        log_P = np.where(P > 0, np.log(P), 0.0)
    entropies = -k * (P * log_P).sum(axis=0)

    # Diversity coefficient
    diversity = 1.0 - entropies

    # Weight normalisation
    div_sum = diversity.sum()
    if div_sum == 0:
        weights = np.ones(n) / n
    else:
        weights = diversity / div_sum

    return {
        "weights": weights,
        "entropies": entropies,
        "diversity": diversity,
    }
