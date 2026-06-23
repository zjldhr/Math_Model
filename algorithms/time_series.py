"""Time Series forecasting helpers - 时间序列.

Port of the MATLAB implementations in TimeSeries时序函/.
Covers simple/weighted moving average and single/double/triple
exponential smoothing.
"""

import numpy as np


# ---------- Moving average ----------


def simple_moving_average(data, window):
    """Compute a simple moving average.

    Parameters
    ----------
    data : array_like
        Time-series observations.
    window : int
        Number of periods in each average (must be >= 2).

    Returns
    -------
    dict with keys:
        smoothed : ndarray – moving averages (length = len(data) - window + 1)
        forecast : float – one-step-ahead forecast (last smoothed value)
    """
    y = np.asarray(data, dtype=float)
    n = len(y)
    if window < 2:
        raise ValueError("window must be >= 2")
    if window > n:
        raise ValueError("window must be <= length of data")

    smoothed = np.array([y[i : i + window].mean() for i in range(n - window + 1)])
    return {"smoothed": smoothed, "forecast": float(smoothed[-1])}


def weighted_moving_average(data, weights):
    """Compute a weighted moving average.

    Parameters
    ----------
    data : array_like
        Time-series observations.
    weights : array_like
        Weights for each period in the window (normalised internally).

    Returns
    -------
    dict with keys:
        smoothed : ndarray
        forecast : float
    """
    y = np.asarray(data, dtype=float)
    w = np.asarray(weights, dtype=float)
    w = w / w.sum()
    window = len(w)
    n = len(y)
    if window > n:
        raise ValueError("weights length must be <= length of data")

    smoothed = np.array(
        [np.dot(y[i : i + window], w) for i in range(n - window + 1)]
    )
    return {"smoothed": smoothed, "forecast": float(smoothed[-1])}


# ---------- Exponential smoothing ----------


def single_exponential_smoothing(data, alpha):
    """Single (simple) exponential smoothing.

    Parameters
    ----------
    data : array_like
        Time-series observations (length >= 2).
    alpha : float
        Smoothing parameter in (0, 1).

    Returns
    -------
    dict with keys:
        smoothed : ndarray – smoothed series (same length as data)
        forecast : float – one-step-ahead forecast
    """
    y = np.asarray(data, dtype=float)
    if not 0 < alpha < 1:
        raise ValueError("alpha must be in (0, 1)")
    n = len(y)
    if n < 2:
        raise ValueError("At least 2 data points required")

    s = np.zeros(n)
    s[0] = (y[0] + y[1]) / 2.0  # initial value
    for i in range(1, n):
        s[i] = alpha * y[i - 1] + (1 - alpha) * s[i - 1]

    forecast = alpha * y[-1] + (1 - alpha) * s[-1]
    return {"smoothed": s, "forecast": float(forecast)}


def double_exponential_smoothing(data, alpha):
    """Double exponential smoothing (Brown's linear method).

    Parameters
    ----------
    data : array_like
        Time-series observations (length >= 3).
    alpha : float
        Smoothing parameter in (0, 1).

    Returns
    -------
    dict with keys:
        smoothed : ndarray – level estimates
        forecast : float – one-step-ahead forecast
    """
    y = np.asarray(data, dtype=float)
    if not 0 < alpha < 1:
        raise ValueError("alpha must be in (0, 1)")
    n = len(y)
    if n < 3:
        raise ValueError("At least 3 data points required")

    s1 = np.zeros(n)
    s2 = np.zeros(n)
    s1[0] = y[0]
    s2[0] = y[0]

    for i in range(1, n):
        s1[i] = alpha * y[i] + (1 - alpha) * s1[i - 1]
        s2[i] = alpha * s1[i] + (1 - alpha) * s2[i - 1]

    a_t = 2 * s1[-1] - s2[-1]
    b_t = alpha / (1 - alpha) * (s1[-1] - s2[-1])
    forecast = a_t + b_t

    return {"smoothed": s1, "forecast": float(forecast)}
