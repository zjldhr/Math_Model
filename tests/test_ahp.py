"""Tests for the AHP (Analytic Hierarchy Process) module."""

import numpy as np
import pytest

from algorithms.ahp import (
    consistency_check,
    max_eigenvalue_and_weights,
    total_sort,
)


class TestMaxEigenvalueAndWeights:
    """Tests for max_eigenvalue_and_weights."""

    def test_identity_matrix(self):
        """Identity matrix should have eigenvalue 1 and non-negative weights summing to 1."""
        A = np.eye(3)
        eigval, w = max_eigenvalue_and_weights(A)
        assert eigval == pytest.approx(1.0, abs=1e-10)
        assert w.sum() == pytest.approx(1.0, abs=1e-10)
        assert np.all(w >= 0)

    def test_consistent_3x3(self):
        """A perfectly consistent 3×3 matrix should yield eigenvalue = 3."""
        # w = [0.5, 0.25, 0.25]  →  a_ij = w_i / w_j
        A = [[1, 2, 2], [0.5, 1, 1], [0.5, 1, 1]]
        eigval, w = max_eigenvalue_and_weights(A)
        assert eigval == pytest.approx(3.0, abs=1e-8)
        assert w.sum() == pytest.approx(1.0, abs=1e-10)

    def test_saaty_example(self):
        """Classical Saaty example from the MATLAB ahp_common.m code."""
        A = [[1, 2, 3], [1 / 2, 1, 4], [1 / 6, 1 / 4, 1]]
        eigval, w = max_eigenvalue_and_weights(A)
        assert eigval > 0
        assert w.sum() == pytest.approx(1.0, abs=1e-10)
        assert np.all(w >= 0)

    def test_non_square_raises(self):
        with pytest.raises(ValueError, match="square"):
            max_eigenvalue_and_weights([[1, 2], [3, 4], [5, 6]])

    def test_2x2(self):
        """Simple 2×2 case."""
        A = [[1, 3], [1 / 3, 1]]
        eigval, w = max_eigenvalue_and_weights(A)
        assert eigval == pytest.approx(2.0, abs=1e-8)
        assert w[0] > w[1]

    def test_4x4_positive_reciprocal(self):
        A = [
            [1, 1 / 3, 1 / 5, 1 / 7],
            [3, 1, 1 / 3, 1 / 5],
            [5, 3, 1, 1 / 3],
            [7, 5, 3, 1],
        ]
        eigval, w = max_eigenvalue_and_weights(A)
        assert eigval >= 4.0
        assert w.sum() == pytest.approx(1.0, abs=1e-10)
        # Weights should be in descending order (last criterion is most important)
        assert w[3] > w[2] > w[1] > w[0]


class TestConsistencyCheck:
    """Tests for consistency_check."""

    def test_consistent_matrix_passes(self):
        A = [[1, 2, 2], [0.5, 1, 1], [0.5, 1, 1]]
        result = consistency_check(A)
        assert result["is_consistent"] is True
        assert result["CR"] < 0.10
        assert result["CI"] == pytest.approx(0.0, abs=1e-8)

    def test_saaty_example_consistency(self):
        A = [[1, 2, 3], [1 / 2, 1, 4], [1 / 6, 1 / 4, 1]]
        result = consistency_check(A)
        # This matrix is slightly inconsistent but should still pass
        assert result["CR"] < 0.10
        assert result["is_consistent"] is True
        assert result["RI"] == pytest.approx(0.52)

    def test_highly_inconsistent_matrix(self):
        """A badly inconsistent matrix should fail the check."""
        A = [[1, 9, 1 / 9], [1 / 9, 1, 9], [9, 1 / 9, 1]]
        result = consistency_check(A)
        assert result["CR"] > 0.10
        assert result["is_consistent"] is False

    def test_result_keys(self):
        A = [[1, 2], [0.5, 1]]
        result = consistency_check(A)
        assert set(result.keys()) == {
            "max_eigval", "CI", "RI", "CR", "weights", "is_consistent"
        }

    def test_1x1_matrix(self):
        result = consistency_check([[1]])
        assert result["is_consistent"] is True
        assert result["CI"] == 0.0


class TestTotalSort:
    """Tests for total_sort."""

    def test_basic(self):
        cw = [0.6, 0.4]
        alt_weights = [[0.3, 0.5, 0.2], [0.4, 0.1, 0.5]]
        total = total_sort(cw, alt_weights)
        expected = np.array([0.3 * 0.6 + 0.4 * 0.4, 0.5 * 0.6 + 0.1 * 0.4, 0.2 * 0.6 + 0.5 * 0.4])
        np.testing.assert_allclose(total, expected, atol=1e-10)

    def test_single_criterion(self):
        total = total_sort([1.0], [[0.5, 0.3, 0.2]])
        np.testing.assert_allclose(total, [0.5, 0.3, 0.2], atol=1e-10)

    def test_dimension_mismatch_raises(self):
        with pytest.raises(ValueError, match="must match"):
            total_sort([0.5, 0.5], [[0.3, 0.7]])

    def test_sum_property(self):
        """If all sub-weights and criteria weights sum to 1, total should too."""
        cw = [0.5, 0.3, 0.2]
        alt = [[0.4, 0.6], [0.3, 0.7], [0.5, 0.5]]
        total = total_sort(cw, alt)
        assert total.sum() == pytest.approx(1.0, abs=1e-10)
