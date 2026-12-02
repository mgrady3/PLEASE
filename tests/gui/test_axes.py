import numpy as np
import pytest
from PyQt6 import QtCore, QtGui

from tests.gui.helpers import hover, last_curve, load_stack, mouse_event, select_beam


@pytest.mark.parametrize("kind", ["LEEM", "LEED"])
def test_energy_axis_matches_frame_count(viewer, kind):
    load_stack(viewer, kind)
    data = viewer.leemdat if kind == "LEEM" else viewer.leeddat

    np.testing.assert_allclose(data.elist, [-0.1, 0, 0.1, 0.2], rtol=0, atol=1e-12)


@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="PHY-004: recursive two-decimal rounding loses small steps"
)
@pytest.mark.parametrize("kind", ["LEEM", "LEED"])
def test_energy_axis_preserves_small_steps(viewer, kind):
    load_stack(viewer, kind, minimum=0, step=0.005)
    data = viewer.leemdat if kind == "LEEM" else viewer.leeddat

    np.testing.assert_allclose(data.elist, [0, 0.005, 0.010, 0.015], rtol=0, atol=1e-12)


@pytest.mark.xfail(
    strict=True, raises=pytest.fail.Exception, reason="PHY-004: maximum energy is not checked against frame count"
)
@pytest.mark.parametrize("kind", ["LEEM", "LEED"])
def test_energy_axis_rejects_metadata_count_mismatch(viewer, kind):
    with pytest.raises(ValueError):
        load_stack(viewer, kind, maximum=10)


def test_hover_uses_time_axis(viewer):
    load_stack(viewer, time=True)
    hover(viewer, 2, 3)

    np.testing.assert_allclose(last_curve(viewer.LEEMivplotwidget)[0], [0, 0.25, 0.5, 0.75], rtol=0, atol=1e-12)


@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="PHY-006: pinned LEEM curves use the energy axis for time data"
)
def test_pinned_point_uses_time_axis(viewer):
    load_stack(viewer, time=True)
    hover(viewer, 2, 3)
    viewer.handleLEEMClick(mouse_event(viewer, "LEEM", 2, 3))

    np.testing.assert_allclose(last_curve(viewer.staticLEEMplot)[0], [0, 0.25, 0.5, 0.75], rtol=0, atol=1e-12)


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="PHY-006: LEED curves use the energy axis for time data")
@pytest.mark.parametrize("average", [False, True], ids=["beam", "average"])
def test_leed_extraction_uses_time_axis(viewer, average):
    load_stack(viewer, "LEED", np.ones((7, 7, 4), dtype=np.uint16), time=True)
    select_beam(viewer, 2, 2)
    if average:
        select_beam(viewer, 4, 4)
        viewer.averageLEEDIV()
    else:
        viewer.processLEEDIV()

    np.testing.assert_allclose(last_curve(viewer.LEEDivplotwidget)[0], [0, 0.25, 0.5, 0.75], rtol=0, atol=1e-12)


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="PHY-006: initial LEED time title shows energy and eV")
def test_initial_leed_time_title_has_seconds(viewer):
    load_stack(viewer, "LEED", time=True)

    assert viewer.LEEDTitle.text().endswith("0.0 s")


@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="NAV-001: last image is excluded although navigation advances"
)
@pytest.mark.parametrize("kind", ["LEEM", "LEED"])
def test_navigation_displays_the_last_frame(viewer, kind):
    load_stack(viewer, kind)
    for _ in range(3):
        viewer.keyPressEvent(
            QtGui.QKeyEvent(QtCore.QEvent.Type.KeyPress, QtCore.Qt.Key.Key_Right, QtCore.Qt.KeyboardModifier.NoModifier)
        )
    image = viewer.LEEMimage if kind == "LEEM" else viewer.LEEDimage

    np.testing.assert_array_equal(image.image, [[320, 310, 300], [321, 311, 301], [322, 312, 302], [323, 313, 303]])
