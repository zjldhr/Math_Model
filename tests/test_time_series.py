"""Tests for the Time Series module."""

import numpy as np
import pytest

from algorithms.time_series import (
    double_exponential_smoothing,
    simple_moving_average,
    single_exponential_smoothing,
    weighted_moving_average,
)


class TestSimpleMovingAverage:
    """Tests for simple_moving_average."""

    def test_basic(self):
        data = [1, 2, 3, 4, 5]
        result = simple_moving_average(data, window=3)
        np.testing.assert_allclose(result["smoothed"], [2.0, 3.0, 4.0])
        assert result["forecast"] == pytest.approx(4.0)

    def test_constant_series(self):
        data = [5, 5, 5, 5, 5]
        result = simple_moving_average(data, window=3)
        np.testing.assert_allclose(result["smoothed"], [5.0, 5.0, 5.0])

    def test_window_equals_length(self):
        data = [1, 2, 3]
        result = simple_moving_average(data, window=3)
        assert len(result["smoothed"]) == 1
        assert result["smoothed"][0] == pytest.approx(2.0)

    def test_window_2(self):
        data = [10, 20, 30]
        result = simple_moving_average(data, window=2)
        np.testing.assert_allclose(result["smoothed"], [15.0, 25.0])

    def test_matlab_example(self):
        """Based on the MATLAB simple_moving_average.m example."""
        y = [533.8, 574.6, 606.9, 649.8, 705.1, 772.0, 816.4, 892.7, 963.9, 1015.1, 1102.7]
        result = simple_moving_average(y, window=4)
        # First average: (533.8 + 574.6 + 606.9 + 649.8) / 4
        expected_first = (533.8 + 574.6 + 606.9 + 649.8) / 4
        assert result["smoothed"][0] == pytest.approx(expected_first)

    def test_window_too_small_raises(self):
        with pytest.raises(ValueError, match="window must be >= 2"):
            simple_moving_average([1, 2, 3], window=1)

    def test_window_too_large_raises(self):
        with pytest.raises(ValueError, match="window must be <= length"):
            simple_moving_average([1, 2], window=5)


class TestWeightedMovingAverage:
    """Tests for weighted_moving_average."""

    def test_equal_weights_same_as_simple(self):
        data = [1, 2, 3, 4, 5]
        result_w = weighted_moving_average(data, weights=[1, 1, 1])
        result_s = simple_moving_average(data, window=3)
        np.testing.assert_allclose(result_w["smoothed"], result_s["smoothed"])

    def test_custom_weights(self):
        data = [10, 20, 30]
        # Weights [1, 3] → normalised [0.25, 0.75]
        result = weighted_moving_average(data, weights=[1, 3])
        expected = [10 * 0.25 + 20 * 0.75, 20 * 0.25 + 30 * 0.75]
        np.testing.assert_allclose(result["smoothed"], expected)

    def test_single_weight(self):
        data = [5, 10, 15]
        result = weighted_moving_average(data, weights=[1])
        np.testing.assert_allclose(result["smoothed"], [5, 10, 15])

    def test_weights_too_long_raises(self):
        with pytest.raises(ValueError, match="weights length"):
            weighted_moving_average([1, 2], weights=[1, 1, 1])


class TestSingleExponentialSmoothing:
    """Tests for single_exponential_smoothing."""

    def test_basic(self):
        data = [50, 52, 47, 51, 49, 48, 51, 40, 48, 52, 51, 59]
        result = single_exponential_smoothing(data, alpha=0.5)
        assert len(result["smoothed"]) == len(data)
        assert isinstance(result["forecast"], float)

    def test_alpha_near_1_follows_data(self):
        """High alpha tracks the data closely."""
        data = [10, 20, 30, 40]
        result = single_exponential_smoothing(data, alpha=0.99)
        # forecast ≈ last value
        assert result["forecast"] == pytest.approx(40.0, rel=0.1)

    def test_alpha_near_0_is_flat(self):
        """Low alpha produces a very smooth (slowly changing) series."""
        data = [100, 200, 300, 400]
        result = single_exponential_smoothing(data, alpha=0.01)
        # Smoothed series should barely move from the initial value
        assert abs(result["smoothed"][-1] - result["smoothed"][0]) < 10

    def test_invalid_alpha_raises(self):
        with pytest.raises(ValueError, match="alpha"):
            single_exponential_smoothing([1, 2, 3], alpha=0.0)
        with pytest.raises(ValueError, match="alpha"):
            single_exponential_smoothing([1, 2, 3], alpha=1.0)
        with pytest.raises(ValueError, match="alpha"):
            single_exponential_smoothing([1, 2, 3], alpha=-0.5)

    def test_too_few_points_raises(self):
        with pytest.raises(ValueError, match="At least 2"):
            single_exponential_smoothing([5], alpha=0.5)

    def test_constant_series(self):
        data = [10, 10, 10, 10]
        result = single_exponential_smoothing(data, alpha=0.5)
        assert result["forecast"] == pytest.approx(10.0)


class TestDoubleExponentialSmoothing:
    """Tests for double_exponential_smoothing."""

    def test_basic(self):
        data = [10, 12, 14, 16, 18]
        result = double_exponential_smoothing(data, alpha=0.5)
        assert len(result["smoothed"]) == len(data)
        assert isinstance(result["forecast"], float)

    def test_linear_trend_extrapolation(self):
        """For a perfect linear series, forecast should extend the trend."""
        data = [10, 20, 30, 40, 50]
        result = double_exponential_smoothing(data, alpha=0.5)
        # The forecast should be > 50 (extrapolating the upward trend)
        assert result["forecast"] > 50

    def test_invalid_alpha_raises(self):
        with pytest.raises(ValueError, match="alpha"):
            double_exponential_smoothing([1, 2, 3], alpha=0.0)

    def test_too_few_points_raises(self):
        with pytest.raises(ValueError, match="At least 3"):
            double_exponential_smoothing([1, 2], alpha=0.5)

    def test_constant_series(self):
        data = [5, 5, 5, 5, 5]
        result = double_exponential_smoothing(data, alpha=0.3)
        assert result["forecast"] == pytest.approx(5.0, abs=0.5)
