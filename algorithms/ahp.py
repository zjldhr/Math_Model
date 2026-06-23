"""Analytic Hierarchy Process (AHP) - 层次分析法.

Port of the MATLAB implementation in AHP层分法/.
Provides consistency checking, weight calculation, and hierarchical
total sorting for multi-criteria decision analysis.
"""

import numpy as np


# Random Consistency Index table (Saaty, up to n=20)
_RI_TABLE = [
    0, 0, 0.52, 0.89, 1.12, 1.26, 1.36, 1.41,
    1.46, 1.49, 1.52, 1.54, 1.56, 1.58, 1.59,
    1.60, 1.61, 1.615, 1.62, 1.63,
]


def _ri(n):
    """Return the Random Consistency Index for matrix size *n*."""
    if n < 1:
        raise ValueError("Matrix size must be >= 1")
    if n <= len(_RI_TABLE):
        return _RI_TABLE[n - 1]
    return _RI_TABLE[-1]


def max_eigenvalue_and_weights(matrix):
    """Compute the maximum eigenvalue and normalised weight vector.

    Parameters
    ----------
    matrix : array_like
        Square positive reciprocal comparison matrix.

    Returns
    -------
    max_eigval : float
        The largest real eigenvalue of *matrix*.
    weights : numpy.ndarray
        Normalised priority (weight) vector corresponding to the
        largest eigenvalue.
    """
    A = np.asarray(matrix, dtype=float)
    n = A.shape[0]
    if A.shape != (n, n):
        raise ValueError("Input must be a square matrix")

    eigvals, eigvecs = np.linalg.eig(A)

    # The Perron root is the eigenvalue with the largest real part.
    # For a positive reciprocal matrix it is always real and positive.
    idx = np.argmax(eigvals.real)
    max_eigval = eigvals[idx].real
    eigvec = np.abs(eigvecs[:, idx].real)

    vec_sum = eigvec.sum()
    if vec_sum == 0:
        weights = np.ones(n) / n
    else:
        weights = eigvec / vec_sum
    return float(max_eigval), weights


def consistency_check(matrix):
    """Perform a consistency check on a comparison matrix.

    Parameters
    ----------
    matrix : array_like
        Square positive reciprocal comparison matrix of size *n*.

    Returns
    -------
    dict with keys:
        max_eigval : float
        CI : float   – Consistency Index
        RI : float   – Random Consistency Index
        CR : float   – Consistency Ratio
        weights : ndarray
        is_consistent : bool – True when CR < 0.10
    """
    A = np.asarray(matrix, dtype=float)
    n = A.shape[0]
    max_eigval, weights = max_eigenvalue_and_weights(A)

    CI = (max_eigval - n) / (n - 1) if n > 1 else 0.0
    RI = _ri(n)
    CR = CI / RI if RI > 0 else 0.0

    return {
        "max_eigval": max_eigval,
        "CI": CI,
        "RI": RI,
        "CR": CR,
        "weights": weights,
        "is_consistent": CR < 0.10,
    }


def total_sort(criteria_weights, alternative_weight_matrices):
    """Compute hierarchical total-sort weights.

    Parameters
    ----------
    criteria_weights : array_like, shape (m,)
        Weight vector for *m* criteria (from the criteria-level AHP).
    alternative_weight_matrices : array_like, shape (m, k)
        Each row *i* contains the *k* alternative weights under
        criterion *i*.

    Returns
    -------
    total_weights : numpy.ndarray, shape (k,)
        Combined priority scores for each alternative.
    """
    w = np.asarray(criteria_weights, dtype=float)
    W = np.asarray(alternative_weight_matrices, dtype=float)
    if W.shape[0] != len(w):
        raise ValueError(
            "Number of rows in alternative_weight_matrices must match "
            "the length of criteria_weights"
        )
    return W.T @ w
