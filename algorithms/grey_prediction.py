"""Grey Prediction Model GM(1,1) - 灰色预测.

Port of the MATLAB implementations in GreySystem灰系/.
Implements the classic GM(1,1) accumulating generation prediction model
with residual error analysis.
"""

import numpy as np


def gm11_predict(x0, forecast_steps=1):
    """Run a GM(1,1) grey prediction model.

    Parameters
    ----------
    x0 : array_like
        Original non-negative time-series data (length >= 4).
    forecast_steps : int
        Number of future steps to forecast beyond the original data.

    Returns
    -------
    dict with keys:
        a : float – development coefficient
        b : float – grey input coefficient
        fitted : ndarray – fitted values for the original data length
        forecast : ndarray – forecasted values (length = forecast_steps)
        residuals : ndarray – x0 - fitted
        relative_errors : ndarray – |residuals| / x0
    """
    x0 = np.asarray(x0, dtype=float)
    n = len(x0)
    if n < 4:
        raise ValueError("At least 4 data points are required for GM(1,1)")
    if np.any(x0 <= 0):
        raise ValueError("All data values must be positive for GM(1,1)")

    # 1-AGO (Accumulated Generating Operation)
    x1 = np.cumsum(x0)

    # Mean generation of consecutive neighbours
    z1 = 0.5 * (x1[:-1] + x1[1:])

    # Build the data matrix B and vector Y
    B = np.column_stack((-z1, np.ones(n - 1)))
    Y = x0[1:]

    # Least-squares estimation of [a, b]
    params = np.linalg.lstsq(B, Y, rcond=None)[0]
    a, b = float(params[0]), float(params[1])

    # Predicted cumulative series: x1_hat(k) = (x0[0] - b/a) * exp(-a*k) + b/a
    total_len = n + forecast_steps
    k = np.arange(total_len)
    x1_hat = (x0[0] - b / a) * np.exp(-a * k) + b / a

    # Inverse AGO to recover original-scale predictions
    x0_hat = np.zeros(total_len)
    x0_hat[0] = x0[0]
    x0_hat[1:] = np.diff(x1_hat)

    fitted = x0_hat[:n]
    forecast = x0_hat[n:]

    residuals = x0 - fitted
    relative_errors = np.abs(residuals) / x0

    return {
        "a": a,
        "b": b,
        "fitted": fitted,
        "forecast": forecast,
        "residuals": residuals,
        "relative_errors": relative_errors,
    }


def level_ratio_test(x0):
    """Compute class-ratio and check GM(1,1) applicability.

    Parameters
    ----------
    x0 : array_like
        Original time-series data (length >= 2).

    Returns
    -------
    dict with keys:
        lambdas : ndarray – class-ratio λ(k) = x0(k-1)/x0(k)
        lower_bound : float
        upper_bound : float
        is_applicable : bool – True when all λ fall in the admissible range
    """
    x0 = np.asarray(x0, dtype=float)
    n = len(x0)
    if n < 2:
        raise ValueError("At least 2 data points are required")

    lambdas = x0[:-1] / x0[1:]
    lower = np.exp(-2.0 / (n + 1))
    upper = np.exp(2.0 / (n + 1))

    return {
        "lambdas": lambdas,
        "lower_bound": float(lower),
        "upper_bound": float(upper),
        "is_applicable": bool(np.all((lambdas >= lower) & (lambdas <= upper))),
    }
