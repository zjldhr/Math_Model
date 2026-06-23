"""Tests for the Grey Prediction GM(1,1) module."""

import numpy as np
import pytest

from algorithms.grey_prediction import gm11_predict, level_ratio_test


class TestLevelRatioTest:
    """Tests for level_ratio_test."""

    def test_constant_series(self):
        result = level_ratio_test([10, 10, 10, 10])
        np.testing.assert_allclose(result["lambdas"], [1.0, 1.0, 1.0])
        assert result["is_applicable"] is True

    def test_slowly_growing_series(self):
        data = [71.1, 72.4, 72.4, 72.1, 71.4, 72.0, 71.6]
        result = level_ratio_test(data)
        assert len(result["lambdas"]) == 6
        assert result["lower_bound"] < 1.0 < result["upper_bound"]

    def test_wildly_varying_series(self):
        data = [1, 100, 1, 100]
        result = level_ratio_test(data)
        assert result["is_applicable"] is False

    def test_minimum_length(self):
        result = level_ratio_test([5, 6])
        assert len(result["lambdas"]) == 1

    def test_too_short_raises(self):
        with pytest.raises(ValueError, match="At least 2"):
            level_ratio_test([5])


class TestGM11Predict:
    """Tests for gm11_predict."""

    def test_basic_prediction(self):
        """Verify GM(1,1) produces fitted values close to original."""
        data = [71.1, 72.4, 72.4, 72.1, 71.4, 72.0, 71.6]
        result = gm11_predict(data, forecast_steps=2)
        assert len(result["fitted"]) == len(data)
        assert len(result["forecast"]) == 2
        assert result["fitted"][0] == data[0]  # First value is always exact
        # Relative errors should be small for this smooth series
        assert np.all(result["relative_errors"] < 0.10)

    def test_growing_series(self):
        data = [100, 120, 140, 160, 180, 200]
        result = gm11_predict(data, forecast_steps=3)
        assert len(result["forecast"]) == 3
        # Forecast should continue growing
        assert result["forecast"][-1] > result["fitted"][-1]

    def test_coefficients_type(self):
        data = [10, 12, 15, 18, 22]
        result = gm11_predict(data)
        assert isinstance(result["a"], float)
        assert isinstance(result["b"], float)

    def test_residuals_shape(self):
        data = [50, 55, 60, 65, 70]
        result = gm11_predict(data)
        assert result["residuals"].shape == (5,)
        assert result["relative_errors"].shape == (5,)

    def test_too_few_points_raises(self):
        with pytest.raises(ValueError, match="At least 4"):
            gm11_predict([1, 2, 3])

    def test_negative_data_raises(self):
        with pytest.raises(ValueError, match="positive"):
            gm11_predict([1, -2, 3, 4])

    def test_zero_data_raises(self):
        with pytest.raises(ValueError, match="positive"):
            gm11_predict([0, 1, 2, 3])

    def test_forecast_steps_zero(self):
        data = [10, 12, 14, 16]
        result = gm11_predict(data, forecast_steps=0)
        assert len(result["forecast"]) == 0

    def test_large_forecast_steps(self):
        data = [100, 110, 120, 130]
        result = gm11_predict(data, forecast_steps=10)
        assert len(result["forecast"]) == 10

    def test_result_keys(self):
        data = [5, 6, 7, 8]
        result = gm11_predict(data)
        expected_keys = {"a", "b", "fitted", "forecast", "residuals", "relative_errors"}
        assert set(result.keys()) == expected_keys
