"""Fuzzy Comprehensive Evaluation - 模糊综合评价.

Port of the MATLAB implementation in FuzzyMathematicalModel模数模/.
Supports single-level and multi-level fuzzy comprehensive evaluation.
"""

import numpy as np


def fuzzy_comprehensive_eval(weights, membership_matrix):
    """Perform a single-level fuzzy comprehensive evaluation.

    Parameters
    ----------
    weights : array_like, shape (m,)
        Factor weight vector (should sum to 1).
    membership_matrix : array_like, shape (m, n)
        Fuzzy membership matrix – each row gives the membership
        degrees of factor *i* across *n* evaluation grades.

    Returns
    -------
    dict with keys:
        result : ndarray, shape (n,) – fuzzy evaluation result vector
        grade_index : int – index of the grade with the highest membership
    """
    w = np.asarray(weights, dtype=float).ravel()
    R = np.asarray(membership_matrix, dtype=float)

    if R.ndim != 2:
        raise ValueError("membership_matrix must be 2-D")
    if len(w) != R.shape[0]:
        raise ValueError(
            "Length of weights must equal the number of rows in membership_matrix"
        )

    # Normalise weights
    w_sum = w.sum()
    if w_sum > 0:
        w = w / w_sum

    # Fuzzy composition: B = w · R
    B = w @ R

    # Normalise result
    b_sum = B.sum()
    if b_sum > 0:
        B = B / b_sum

    return {
        "result": B,
        "grade_index": int(np.argmax(B)),
    }


def multi_level_fuzzy_eval(criteria_weights, factor_weights_list, membership_matrices):
    """Perform a multi-level (two-level) fuzzy comprehensive evaluation.

    Parameters
    ----------
    criteria_weights : array_like, shape (p,)
        Weight vector for *p* top-level criteria.
    factor_weights_list : list of array_like
        Each element is the factor weight vector for one criterion.
    membership_matrices : list of array_like
        Each element is the membership matrix for one criterion.

    Returns
    -------
    dict with keys:
        first_level : list of ndarray – evaluation result for each criterion
        final_result : ndarray – combined evaluation result
        grade_index : int – best grade index of the final result
    """
    cw = np.asarray(criteria_weights, dtype=float).ravel()
    p = len(cw)
    if len(factor_weights_list) != p or len(membership_matrices) != p:
        raise ValueError(
            "Number of criteria must match lengths of factor_weights_list "
            "and membership_matrices"
        )

    first_level = []
    for fw, R in zip(factor_weights_list, membership_matrices):
        res = fuzzy_comprehensive_eval(fw, R)
        first_level.append(res["result"])

    # Stack first-level results as rows of a new membership matrix
    R_combined = np.vstack(first_level)
    final = fuzzy_comprehensive_eval(cw, R_combined)

    return {
        "first_level": first_level,
        "final_result": final["result"],
        "grade_index": final["grade_index"],
    }
