import numpy as np
import pytest

from tests.gui.export_helpers import export_curves, read_curve
from tests.gui.helpers import hover, load_stack, mouse_event, select_beam


@pytest.mark.parametrize(
    "smooth,expected",
    [(False, [0, 1, 2, 3, 4, 5]), (True, [1, 1, 1.5, 2.5, 3.5, 4.25])],
    ids=["raw", "smoothed"],
)
def test_leem_export_obeys_output_smoothing_only(viewer, monkeypatch, tmp_path, smooth, expected):
    load_stack(viewer, data=np.tile(np.arange(6), (3, 4, 1)).astype(np.uint16), minimum=0, step=1)
    viewer.smoothLEEMplot = not smooth
    viewer.smoothLEEMoutput = smooth
    viewer.toggleReflectivity("LEEM")
    hover(viewer, 1, 1)
    viewer.handleLEEMClick(mouse_event(viewer, "LEEM", 1, 1))
    export_curves(viewer, monkeypatch, tmp_path, "LEEM")

    header, rows = read_curve(tmp_path / "curve0.txt")
    assert header == ["E", "I"]
    np.testing.assert_allclose(rows, list(zip(range(6), expected)), rtol=1e-12, atol=1e-12)


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="PHY-002: exported LEED mean divides nine pixels by four")
def test_leed_export_uses_inclusive_fractional_mean(viewer, monkeypatch, tmp_path):
    data = np.zeros((3, 3, 4), dtype=np.uint16)
    data[1, 1, :] = [1, 2, 3, 4]
    load_stack(viewer, "LEED", data)
    select_beam(viewer, 1, 1)
    export_curves(viewer, monkeypatch, tmp_path, "LEED")

    _, rows = read_curve(tmp_path / "curve0.txt")
    np.testing.assert_allclose(np.array(rows)[:, 1], [1 / 9, 2 / 9, 3 / 9, 4 / 9], rtol=1e-12, atol=1e-12)


@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="PHY-002: saved average inherits incorrectly scaled beam means"
)
def test_leed_average_export_keeps_equal_beam_weight(viewer, monkeypatch, tmp_path):
    data = np.zeros((9, 12, 4), dtype=np.uint16)
    data[1:4, 1:4, :] = 1
    data[2:7, 6:11, :] = 3
    load_stack(viewer, "LEED", data)
    select_beam(viewer, 2, 2, radius=1)
    select_beam(viewer, 4, 8, radius=2)
    viewer.averageLEEDIV()
    viewer.outputLEEDAverage = True
    export_curves(viewer, monkeypatch, tmp_path, "LEED")

    _, rows = read_curve(tmp_path / "curve.txt")
    np.testing.assert_allclose(np.array(rows)[:, 1], [2] * 4, rtol=1e-12, atol=1e-12)


@pytest.fixture(params=["LEEM", "LEED"])
def time_export(viewer, monkeypatch, tmp_path, request):
    kind = request.param
    load_stack(viewer, kind, np.ones((3, 3, 4), dtype=np.uint16), time=True)
    if kind == "LEEM":
        hover(viewer, 1, 1)
        viewer.handleLEEMClick(mouse_event(viewer, kind, 1, 1))
    else:
        select_beam(viewer, 1, 1)
    export_curves(viewer, monkeypatch, tmp_path, kind)
    return read_curve(tmp_path / "curve0.txt")


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="PHY-006: time exports contain the energy axis")
def test_time_export_uses_seconds_axis(time_export):
    _, rows = time_export

    np.testing.assert_allclose(np.array(rows)[:, 0], [0, 0.25, 0.5, 0.75], rtol=0, atol=1e-12)


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="PHY-006: time exports retain the energy header")
def test_time_export_labels_time_header(time_export):
    header, _ = time_export

    assert header == ["t", "I"]


@pytest.fixture
def background_exports(viewer, monkeypatch, tmp_path):
    data = np.zeros((100, 160, 12), dtype=np.uint16)
    load_stack(viewer, "LEED", data, minimum=0, step=1)
    select_beam(viewer, 50, 40, radius=5)
    select_beam(viewer, 50, 110, radius=5)
    viewer.LEEDAutoBackgroundSelection2()
    if len(viewer.LEEDBackgroundcenters) != 12:
        pytest.fail("Two valid beams did not create twelve background windows")
    for frame, (column, row) in enumerate(viewer.LEEDBackgroundcenters):
        data[row - 1 : row + 2, column - 1 : column + 2, frame] = 1
    export_curves(viewer, monkeypatch, tmp_path, "LEED")
    return tmp_path


def test_background_export_preserves_filenames_and_rows(background_exports):
    names = {f"curvebeam_{beam}.txt" for beam in range(2)}
    names.update(f"curvebeam_{beam}bkgd_{background}.txt" for beam in range(2) for background in range(6))

    assert {path.name for path in background_exports.iterdir()} == names
    for name in names:
        header, rows = read_curve(background_exports / name)
        assert header == ["E", "I"]
        np.testing.assert_array_equal(np.array(rows)[:, 0], range(12))


@pytest.mark.parametrize(
    "beam",
    [
        0,
        pytest.param(
            1,
            marks=pytest.mark.xfail(
                strict=True,
                raises=AssertionError,
                reason="PHY-008: second beam exports backgrounds starting at index one instead of six",
            ),
        ),
    ],
)
def test_export_associates_each_background_with_its_beam(background_exports, beam):
    for background in range(6):
        _, rows = read_curve(background_exports / f"curvebeam_{beam}bkgd_{background}.txt")

        assert np.flatnonzero(np.array(rows)[:, 1]).tolist() == [beam * 6 + background]


@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="PHY-008: automatic backgrounds are stored outside the frame"
)
def test_automatic_background_rejects_out_of_frame_windows(viewer):
    load_stack(viewer, "LEED", np.zeros((40, 40, 4), dtype=np.uint16))
    select_beam(viewer, 5, 5, radius=5)
    viewer.LEEDAutoBackgroundSelection2()

    assert viewer.LEEDBackgroundrects == []
