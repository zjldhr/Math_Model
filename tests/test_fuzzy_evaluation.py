"""Tests for the Fuzzy Comprehensive Evaluation module."""

import numpy as np
import pytest

from algorithms.fuzzy_evaluation import (
    fuzzy_comprehensive_eval,
    multi_level_fuzzy_eval,
)


class TestFuzzyComprehensiveEval:
    """Tests for fuzzy_comprehensive_eval."""

    def test_basic_evaluation(self):
        weights = [0.3, 0.5, 0.2]
        R = [
            [0.1, 0.3, 0.4, 0.2],
            [0.2, 0.4, 0.3, 0.1],
            [0.0, 0.2, 0.5, 0.3],
        ]
        result = fuzzy_comprehensive_eval(weights, R)
        assert result["result"].shape == (4,)
        assert result["result"].sum() == pytest.approx(1.0, abs=1e-10)

    def test_single_dominant_factor(self):
        """When one factor has weight 1, the result equals that factor's row."""
        weights = [1.0, 0.0]
        R = [[0.2, 0.8], [0.9, 0.1]]
        result = fuzzy_comprehensive_eval(weights, R)
        np.testing.assert_allclose(result["result"], [0.2, 0.8], atol=1e-10)

    def test_grade_index(self):
        weights = [0.5, 0.5]
        R = [[0.1, 0.9], [0.3, 0.7]]
        result = fuzzy_comprehensive_eval(weights, R)
        assert result["grade_index"] == 1  # second grade dominates

    def test_unnormalised_weights(self):
        """Weights that don't sum to 1 should be normalised internally."""
        weights = [2, 3]
        R = [[0.5, 0.5], [0.4, 0.6]]
        result = fuzzy_comprehensive_eval(weights, R)
        assert result["result"].sum() == pytest.approx(1.0, abs=1e-10)

    def test_dimension_mismatch_raises(self):
        with pytest.raises(ValueError, match="Length"):
            fuzzy_comprehensive_eval([0.5, 0.5], [[0.1, 0.9]])

    def test_non_2d_raises(self):
        with pytest.raises(ValueError, match="2-D"):
            fuzzy_comprehensive_eval([1.0], [0.5, 0.5])

    def test_equal_weights(self):
        weights = [1, 1, 1]
        R = [
            [0.2, 0.3, 0.5],
            [0.4, 0.4, 0.2],
            [0.6, 0.3, 0.1],
        ]
        result = fuzzy_comprehensive_eval(weights, R)
        assert len(result["result"]) == 3


class TestMultiLevelFuzzyEval:
    """Tests for multi_level_fuzzy_eval."""

    def test_two_criteria(self):
        criteria_weights = [0.6, 0.4]
        factor_weights_list = [[0.5, 0.5], [0.3, 0.7]]
        membership_matrices = [
            [[0.1, 0.3, 0.6], [0.2, 0.5, 0.3]],
            [[0.4, 0.4, 0.2], [0.1, 0.2, 0.7]],
        ]
        result = multi_level_fuzzy_eval(
            criteria_weights, factor_weights_list, membership_matrices
        )
        assert len(result["first_level"]) == 2
        assert result["final_result"].shape == (3,)
        assert result["final_result"].sum() == pytest.approx(1.0, abs=1e-10)
        assert 0 <= result["grade_index"] <= 2

    def test_single_criterion_degenerates(self):
        """Single criterion multi-level should match single-level evaluation."""
        w = [1.0]
        fw = [[0.4, 0.6]]
        R = [[[0.2, 0.8], [0.5, 0.5]]]
        result = multi_level_fuzzy_eval(w, fw, R)
        expected = fuzzy_comprehensive_eval(fw[0], R[0])
        np.testing.assert_allclose(
            result["final_result"], expected["result"], atol=1e-10
        )

    def test_dimension_mismatch_raises(self):
        with pytest.raises(ValueError, match="Number of criteria"):
            multi_level_fuzzy_eval(
                [0.5, 0.5],
                [[0.5, 0.5]],
                [[[0.1, 0.9], [0.3, 0.7]]],
            )

    def test_result_keys(self):
        result = multi_level_fuzzy_eval(
            [1.0],
            [[1.0]],
            [[[0.3, 0.7]]],
        )
        assert set(result.keys()) == {"first_level", "final_result", "grade_index"}
