import numpy as np
import pytest


WINDOWS = ["flat", "hanning", "hamming", "bartlett", "blackman"]
RAMP_EXPECTATIONS = {
    "flat": [1, 1, 1.5, 2.5, 3.5, 4.25],
    "hanning": [0.5, 0.5, 1.5, 2.5, 3.5, 4.5],
    "hamming": [101 / 170, 101 / 170, 1.5, 2.5, 3.5, 757 / 170],
    "bartlett": [0.5, 0.5, 1.5, 2.5, 3.5, 4.5],
    "blackman": [0.5, 0.5, 1.5, 2.5, 3.5, 4.5],
}
IMPULSE_EXPECTATIONS = {
    "flat": [0.25, 0.25, 0.25, 0.25, 0.25, 0],
    "hanning": [0, 0, 0.5, 0.5, 0, 0],
    "hamming": [4 / 85, 4 / 85, 77 / 170, 77 / 170, 4 / 85, 0],
    "bartlett": [0, 0, 0.5, 0.5, 0, 0],
    "blackman": [0, 0, 0.5, 0.5, 0, 0],
}


@pytest.mark.parametrize("window", WINDOWS)
def test_smoothing_preserves_constant_curve(legacy_functions, window):
    actual = legacy_functions.smooth(np.full(6, 7, dtype=np.uint16), 4, window)

    np.testing.assert_allclose(actual, [7] * 6, rtol=1e-12, atol=1e-12)
    assert actual.dtype == np.float64


@pytest.mark.parametrize("window", WINDOWS)
def test_smoothing_ramp_alignment_and_endpoints(legacy_functions, window):
    actual = legacy_functions.smooth(np.arange(6, dtype=np.uint16), 4, window)

    np.testing.assert_allclose(actual, RAMP_EXPECTATIONS[window], rtol=1e-12, atol=1e-12)


@pytest.mark.parametrize("window", WINDOWS)
def test_smoothing_impulse_alignment_and_endpoints(legacy_functions, window):
    actual = legacy_functions.smooth(np.array([0, 0, 1, 0, 0, 0]), 4, window)

    np.testing.assert_allclose(actual, IMPULSE_EXPECTATIONS[window], rtol=1e-12, atol=1e-12)


def test_odd_smoothing_length_rounds_up(legacy_functions):
    actual = legacy_functions.smooth(np.arange(6), 3, "flat")

    np.testing.assert_allclose(actual, RAMP_EXPECTATIONS["flat"], rtol=1e-12, atol=1e-12)


@pytest.mark.parametrize("length", [4, 6])
def test_valid_smoothing_keeps_input_length(legacy_functions, length):
    assert len(legacy_functions.smooth(np.arange(6), length, "flat")) == 6


@pytest.mark.xfail(
    strict=True,
    raises=pytest.fail.Exception,
    reason="PHY-009: invalid smoothing parameters do not raise a validation error",
)
@pytest.mark.parametrize(
    "curve,length,window",
    [
        ([0, 1, 2, 3], 2, "flat"),
        ([0, 1, 2, 3], 4, "unknown"),
        ([0, 1], 4, "flat"),
        ([0, 1, 2, 3], True, "flat"),
        ([0, np.nan, 2, 3], 4, "flat"),
        ([0, np.inf, 2, 3], 4, "flat"),
    ],
    ids=["too-small", "unknown-window", "too-short", "boolean-length", "nan", "infinity"],
)
def test_smoothing_rejects_invalid_parameters(legacy_functions, curve, length, window):
    with pytest.raises(ValueError):
        legacy_functions.smooth(np.array(curve), length, window)
