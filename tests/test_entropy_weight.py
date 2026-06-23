"""Tests for the Entropy Weight Method module."""

import numpy as np
import pytest

from algorithms.entropy_weight import entropy_weight


class TestEntropyWeight:
    """Tests for entropy_weight."""

    def test_uniform_data_equal_weights(self):
        """When all columns are identical, entropy is max → weights are equal."""
        M = [[1, 2], [1, 2], [1, 2]]
        result = entropy_weight(M)
        np.testing.assert_allclose(result["weights"], [0.5, 0.5], atol=1e-10)

    def test_one_varied_column_gets_more_weight(self):
        """A column with more variation has higher information and gets more weight."""
        M = [
            [10, 5],
            [10, 10],
            [10, 15],
            [10, 20],
        ]
        result = entropy_weight(M)
        assert result["weights"][1] > result["weights"][0]

    def test_weights_sum_to_one(self):
        M = np.random.rand(5, 4) + 0.1
        result = entropy_weight(M)
        assert result["weights"].sum() == pytest.approx(1.0, abs=1e-10)

    def test_entropies_in_range(self):
        M = np.random.rand(10, 3) + 0.01
        result = entropy_weight(M)
        assert np.all(result["entropies"] >= 0)
        assert np.all(result["entropies"] <= 1.0 + 1e-10)

    def test_diversity_relation(self):
        M = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
        result = entropy_weight(M)
        np.testing.assert_allclose(
            result["diversity"], 1.0 - result["entropies"], atol=1e-10
        )

    def test_negative_values_raise(self):
        with pytest.raises(ValueError, match="non-negative"):
            entropy_weight([[-1, 2], [3, 4]])

    def test_1d_raises(self):
        with pytest.raises(ValueError, match="2-D"):
            entropy_weight([1, 2, 3])

    def test_single_alternative_raises(self):
        with pytest.raises(ValueError, match="At least 2"):
            entropy_weight([[1, 2]])

    def test_result_keys(self):
        M = [[1, 2], [3, 4], [5, 6]]
        result = entropy_weight(M)
        assert set(result.keys()) == {"weights", "entropies", "diversity"}

    def test_zero_column_handled(self):
        """A column of zeros should not cause division errors."""
        M = [[0, 5], [0, 10], [0, 15]]
        result = entropy_weight(M)
        assert not np.any(np.isnan(result["weights"]))
        assert result["weights"].sum() == pytest.approx(1.0, abs=1e-10)

    def test_large_matrix(self):
        np.random.seed(42)
        M = np.random.rand(100, 10) + 0.01
        result = entropy_weight(M)
        assert result["weights"].shape == (10,)
        assert result["weights"].sum() == pytest.approx(1.0, abs=1e-10)
