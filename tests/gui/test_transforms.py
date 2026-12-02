import numpy as np
import pytest

from tests.gui.helpers import hover, last_curve, load_stack


def test_hover_normalizes_by_raw_maximum(viewer):
    load_stack(viewer, data=np.tile([2, 4, 1], (3, 4, 1)).astype(np.uint16))
    viewer.toggleReflectivity("LEEM")
    hover(viewer, 1, 1)

    np.testing.assert_allclose(last_curve(viewer.LEEMivplotwidget)[1], [0.5, 1, 0.25], rtol=1e-12, atol=1e-12)


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="PHY-007: zero intensity normalizes to NaN")
def test_zero_reflectivity_is_finite_zero(viewer):
    load_stack(viewer, data=np.zeros((3, 4, 3), dtype=np.uint16))
    viewer.toggleReflectivity("LEEM")
    with np.errstate(divide="ignore", invalid="ignore"):
        hover(viewer, 1, 1)

    np.testing.assert_array_equal(last_curve(viewer.LEEMivplotwidget)[1], [0, 0, 0])


@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="PHY-005: hover cache truncates smoothed values to uint16"
)
def test_repeated_smoothed_hover_keeps_fractional_values(viewer):
    load_stack(viewer, data=np.tile(np.arange(6), (3, 4, 1)).astype(np.uint16))
    viewer.smoothLEEMplot = True
    hover(viewer, 1, 1)
    hover(viewer, 1, 1)

    np.testing.assert_allclose(
        last_curve(viewer.LEEMivplotwidget)[1], [1, 1, 1.5, 2.5, 3.5, 4.25], rtol=1e-12, atol=1e-12
    )


@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="PHY-007: reflectivity toggle leaves old smoothed values cached"
)
def test_reflectivity_toggle_invalidates_smoothed_hover(viewer):
    load_stack(viewer, data=np.full((3, 4, 6), 10, dtype=np.uint16))
    viewer.smoothLEEMplot = True
    hover(viewer, 1, 1)
    viewer.toggleReflectivity("LEEM")
    hover(viewer, 1, 1)

    np.testing.assert_allclose(last_curve(viewer.LEEMivplotwidget)[1], [1] * 6, rtol=1e-12, atol=1e-12)


def test_smoothing_setting_change_recomputes_hover(viewer):
    load_stack(viewer, data=np.tile(np.arange(6), (3, 4, 1)).astype(np.uint16))
    viewer.smoothLEEMplot = True
    hover(viewer, 1, 1)
    viewer.smooth_LEEM_window_type_menu.setCurrentText("Hanning")
    viewer.LEEM_window_len_entry.setText("4")
    viewer.validate_smoothing_settings("LEEM")
    hover(viewer, 1, 1)

    np.testing.assert_allclose(
        last_curve(viewer.LEEMivplotwidget)[1], [0.5, 0.5, 1.5, 2.5, 3.5, 4.5], rtol=1e-12, atol=1e-12
    )
