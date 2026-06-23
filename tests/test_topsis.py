"""Tests for the TOPSIS evaluation module."""

import numpy as np
import pytest

from algorithms.topsis import normalize_matrix, topsis


class TestNormalizeMatrix:
    """Tests for normalize_matrix."""

    def test_unit_column(self):
        M = [[3], [4]]
        R = normalize_matrix(M)
        np.testing.assert_allclose(R, [[3 / 5], [4 / 5]])

    def test_identity(self):
        M = np.eye(3)
        R = normalize_matrix(M)
        np.testing.assert_allclose(R, np.eye(3))

    def test_zero_column_handled(self):
        M = [[0, 1], [0, 0]]
        R = normalize_matrix(M)
        np.testing.assert_allclose(R[:, 0], [0, 0])

    def test_shape_preserved(self):
        M = np.random.rand(5, 3)
        R = normalize_matrix(M)
        assert R.shape == (5, 3)

    def test_column_norms_are_one(self):
        M = [[1, 2], [3, 4], [5, 6]]
        R = normalize_matrix(M)
        norms = np.sqrt((R ** 2).sum(axis=0))
        np.testing.assert_allclose(norms, [1.0, 1.0], atol=1e-10)


class TestTopsis:
    """Tests for the main topsis function."""

    def test_dominant_alternative_ranks_first(self):
        """An alternative that dominates on all criteria should rank #1."""
        matrix = [[10, 10, 10], [1, 1, 1], [5, 5, 5]]
        weights = [1, 1, 1]
        is_benefit = [True, True, True]
        result = topsis(matrix, weights, is_benefit)
        assert result["ranking"][0] == 1

    def test_worst_alternative_ranks_last(self):
        matrix = [[10, 10], [1, 1], [5, 5]]
        weights = [0.5, 0.5]
        is_benefit = [True, True]
        result = topsis(matrix, weights, is_benefit)
        assert result["ranking"][1] == 3

    def test_cost_criteria(self):
        """Lower is better for cost criteria."""
        matrix = [[100, 1], [200, 2], [300, 3]]
        weights = [0.5, 0.5]
        is_benefit = [False, False]  # both cost
        result = topsis(matrix, weights, is_benefit)
        assert result["ranking"][0] == 1  # lowest cost → best

    def test_mixed_criteria(self):
        matrix = [[8, 200], [6, 100], [10, 300]]
        weights = [0.6, 0.4]
        is_benefit = [True, False]  # benefit, cost
        result = topsis(matrix, weights, is_benefit)
        # All rankings should be unique
        assert sorted(result["ranking"]) == [1, 2, 3]

    def test_scores_between_0_and_1(self):
        matrix = np.random.rand(4, 3) * 100
        weights = [0.3, 0.5, 0.2]
        is_benefit = [True, False, True]
        result = topsis(matrix, weights, is_benefit)
        assert np.all(result["scores"] >= 0)
        assert np.all(result["scores"] <= 1)

    def test_equal_alternatives(self):
        """Identical alternatives should have equal scores."""
        matrix = [[5, 5], [5, 5], [5, 5]]
        weights = [0.5, 0.5]
        is_benefit = [True, True]
        result = topsis(matrix, weights, is_benefit)
        np.testing.assert_allclose(
            result["scores"], result["scores"][0] * np.ones(3), atol=1e-10
        )

    def test_dimension_mismatch_raises(self):
        with pytest.raises(ValueError, match="length equal"):
            topsis([[1, 2]], [1], [True, True])

    def test_non_2d_raises(self):
        with pytest.raises(ValueError, match="2-D"):
            topsis([1, 2, 3], [1], [True])

    def test_result_keys(self):
        result = topsis([[1, 2], [3, 4]], [0.5, 0.5], [True, True])
        assert set(result.keys()) == {"scores", "ranking", "d_positive", "d_negative"}

    def test_single_alternative(self):
        result = topsis([[5, 10]], [0.5, 0.5], [True, True])
        assert result["ranking"][0] == 1
