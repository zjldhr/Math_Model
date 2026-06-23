"""TOPSIS - Technique for Order Preference by Similarity to Ideal Solution.

A multi-criteria decision-making method that ranks alternatives based on
their geometric distance to the ideal best and ideal worst solutions.
Referenced throughout the repository's evaluation-model examples.
"""

import numpy as np


def normalize_matrix(matrix):
    """Vector-normalise a decision matrix column-wise.

    Parameters
    ----------
    matrix : array_like, shape (m, n)
        Raw decision matrix with *m* alternatives and *n* criteria.

    Returns
    -------
    numpy.ndarray, shape (m, n)
    """
    M = np.asarray(matrix, dtype=float)
    norms = np.sqrt((M ** 2).sum(axis=0))
    norms[norms == 0] = 1.0  # avoid division by zero
    return M / norms


def topsis(matrix, weights, is_benefit):
    """Run the TOPSIS evaluation.

    Parameters
    ----------
    matrix : array_like, shape (m, n)
        Decision matrix – *m* alternatives, *n* criteria.
    weights : array_like, shape (n,)
        Criterion weight vector (will be normalised to sum to 1).
    is_benefit : array_like of bool, shape (n,)
        True for benefit criteria (larger is better),
        False for cost criteria (smaller is better).

    Returns
    -------
    dict with keys:
        scores : ndarray, shape (m,) – closeness coefficients in [0, 1]
        ranking : ndarray, shape (m,) – 1-based ranks (1 = best)
        d_positive : ndarray – distances to ideal best
        d_negative : ndarray – distances to ideal worst
    """
    M = np.asarray(matrix, dtype=float)
    w = np.asarray(weights, dtype=float)
    benefit = np.asarray(is_benefit, dtype=bool)

    if M.ndim != 2:
        raise ValueError("matrix must be 2-D")
    m, n = M.shape
    if len(w) != n or len(benefit) != n:
        raise ValueError("weights and is_benefit must have length equal to the number of criteria")

    # Normalise weights
    w = w / w.sum()

    # Weighted normalised decision matrix
    R = normalize_matrix(M) * w

    # Ideal best and worst
    ideal_best = np.where(benefit, R.max(axis=0), R.min(axis=0))
    ideal_worst = np.where(benefit, R.min(axis=0), R.max(axis=0))

    d_pos = np.sqrt(((R - ideal_best) ** 2).sum(axis=1))
    d_neg = np.sqrt(((R - ideal_worst) ** 2).sum(axis=1))

    denom = d_pos + d_neg
    denom[denom == 0] = 1.0
    scores = d_neg / denom

    ranking = scores.argsort()[::-1].argsort() + 1  # 1-based rank

    return {
        "scores": scores,
        "ranking": ranking,
        "d_positive": d_pos,
        "d_negative": d_neg,
    }
