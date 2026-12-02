import numpy as np
import pytest

from tests.gui.helpers import hover, last_curve, load_stack, mouse_event, select_beam


def test_hover_reads_the_selected_array_pixel(viewer):
    load_stack(viewer)
    hover(viewer, 2, 3)

    np.testing.assert_array_equal(last_curve(viewer.LEEMivplotwidget)[1], [23, 123, 223, 323])


def test_pinned_point_reads_the_selected_array_pixel(viewer):
    load_stack(viewer)
    hover(viewer, 2, 3)
    viewer.handleLEEMClick(mouse_event(viewer, "LEEM", 2, 3))

    np.testing.assert_array_equal(last_curve(viewer.staticLEEMplot)[1], [23, 123, 223, 323])


def test_clear_removes_pinned_curves(viewer):
    load_stack(viewer)
    hover(viewer, 2, 3)
    viewer.handleLEEMClick(mouse_event(viewer, "LEEM", 2, 3))
    viewer.clearLEEMIV()

    assert viewer.staticLEEMplot.getPlotItem().listDataItems() == []


@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="PHY-002: rectangle sum is divided by endpoint differences"
)
@pytest.mark.parametrize("corners", [((0, 1), (1, 2)), ((1, 2), (0, 1))], ids=["forward", "reverse"])
def test_rectangle_mean_counts_inclusive_pixels(viewer, corners):
    load_stack(viewer)
    viewer.clearLEEMWindows()
    for row, column in corners:
        viewer.handleLEEMWindow(mouse_event(viewer, "LEEM", row, column))
    viewer.extractLEEMWindows()

    np.testing.assert_allclose(
        last_curve(viewer.LEEMivplotwidget)[1], [6.5, 106.5, 206.5, 306.5], rtol=1e-12, atol=1e-12
    )


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="PHY-002: nine included pixels are divided by four")
def test_leed_mean_counts_all_nine_pixels(viewer):
    load_stack(viewer, "LEED", np.ones((3, 3, 4), dtype=np.uint16))
    select_beam(viewer, 1, 1)
    viewer.processLEEDIV()

    np.testing.assert_allclose(last_curve(viewer.LEEDivplotwidget)[1], [1] * 4, rtol=1e-12, atol=1e-12)


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="PHY-002: average combines incorrectly scaled beam means")
def test_leed_average_weights_beam_means_equally(viewer):
    data = np.zeros((9, 12, 4), dtype=np.uint16)
    data[1:4, 1:4, :] = 1
    data[2:7, 6:11, :] = 3
    load_stack(viewer, "LEED", data)
    select_beam(viewer, 2, 2, radius=1)
    select_beam(viewer, 4, 8, radius=2)
    viewer.averageLEEDIV()

    np.testing.assert_allclose(last_curve(viewer.LEEDivplotwidget)[1], [2] * 4, rtol=1e-12, atol=1e-12)


@pytest.mark.parametrize("row,column", [(0, 1), (2, 1), (1, 0), (1, 2)])
def test_leed_rejects_windows_crossing_each_edge(viewer, row, column):
    load_stack(viewer, "LEED", np.ones((3, 3, 4), dtype=np.uint16))
    select_beam(viewer, row, column)
    viewer.processLEEDIV()

    assert viewer.LEEDivplotwidget.getPlotItem().listDataItems() == []


def test_undo_leed_selection_removes_only_last_curve(viewer):
    load_stack(viewer, "LEED", np.ones((7, 7, 4), dtype=np.uint16))
    select_beam(viewer, 2, 2)
    select_beam(viewer, 4, 4)
    viewer.undoLEEDSelection()

    assert len(viewer.LEEDivplotwidget.getPlotItem().listDataItems()) == 1


def test_line_profile_uses_current_frame_and_sample_indices(viewer):
    load_stack(viewer)
    viewer.LEEMLineProfileEnabled = True
    for row, column in [(1, 0), (1, 3)]:
        viewer.handleLEEMLineProfile(mouse_event(viewer, "LEEM", row, column))
    viewer.curLEEMIndex = 2
    viewer.extractLEEMLineProfiles()

    x, y = last_curve(viewer.LEEMivplotwidget)
    np.testing.assert_array_equal(x, [0, 1, 2, 3])
    np.testing.assert_array_equal(y, [210, 211, 212, 213])
