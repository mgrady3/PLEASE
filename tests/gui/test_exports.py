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


# SC-EXTRACT: radius 5 gives background radius 1 and center distance 16.
# These literal (column, row) coordinates are hand-calculated, never read
# from the viewer to construct either the image or the expected curves.
BACKGROUND_CENTERS = (
    (50, 96), (36, 88), (36, 72), (50, 64), (63, 72), (63, 88),
    (130, 96), (116, 88), (116, 72), (130, 64), (143, 72), (143, 88),
)


def make_background_exports(viewer, monkeypatch, tmp_path, beams):
    data = np.zeros((160, 200, 14), dtype=np.uint16)
    for frame, (column, row) in enumerate(BACKGROUND_CENTERS):
        data[row, column, frame] = frame + 1
    data[80, 50, 12] = 13
    data[80, 130, 13] = 14
    load_stack(viewer, "LEED", data, minimum=0, step=1)
    for beam in beams:
        select_beam(viewer, 80, (50, 130)[beam], radius=5)
    viewer.LEEDAutoBackgroundSelection2()
    expected_centers = [center for beam in beams for center in BACKGROUND_CENTERS[beam * 6 : beam * 6 + 6]]
    if viewer.LEEDBackgroundcenters != expected_centers:
        pytest.fail(f"Background centers differ from literal geometry: {viewer.LEEDBackgroundcenters}")
    if [item[3] for item in viewer.LEEDBackgroundrects] != [1] * len(expected_centers):
        pytest.fail("Background radii differ from the independent radius-one expectation")
    export_curves(viewer, monkeypatch, tmp_path, "LEED")
    return tmp_path


def read_background_intensity(path):
    header, rows = read_curve(path)
    if header != ["E", "I"]:
        pytest.fail(f"Unexpected export header in {path.name}: {header}")
    values = np.asarray(rows)
    if values.shape != (14, 2):
        pytest.fail(f"Expected fourteen two-column rows in {path.name}, got {values.shape}")
    if not np.array_equal(values[:, 0], np.arange(14)):
        pytest.fail(f"Unexpected energy axis in {path.name}: {values[:, 0]}")
    return values[:, 1]


@pytest.fixture
def background_exports(viewer, monkeypatch, tmp_path):
    return make_background_exports(viewer, monkeypatch, tmp_path, (0, 1))


@pytest.fixture(params=[0, 1], ids=["left", "right"])
def single_beam_background_exports(viewer, monkeypatch, tmp_path, request):
    directory = make_background_exports(viewer, monkeypatch, tmp_path, (request.param,))
    return directory, request.param


@pytest.mark.parametrize("window", ["beam", 0, 1, 2, 3, 4, 5])
@pytest.mark.xfail(
    strict=True, raises=AssertionError,
    reason="PHY-002: beam means divide 121 pixels by 100; backgrounds divide nine by four",
)
def test_background_export_every_intensity(single_beam_background_exports, window):
    directory, beam = single_beam_background_exports
    frame = 12 + beam if window == "beam" else beam * 6 + window
    name = "curvebeam_0.txt" if window == "beam" else f"curvebeam_0bkgd_{window}.txt"
    intensity = read_background_intensity(directory / name)
    expected = np.zeros(14)
    expected[frame] = (frame + 1) / (121 if window == "beam" else 9)
    np.testing.assert_allclose(intensity, expected, rtol=1e-12, atol=1e-12)


def test_background_export_preserves_filenames_and_rows(background_exports):
    names = {f"curvebeam_{beam}.txt" for beam in range(2)}
    names.update(f"curvebeam_{beam}bkgd_{background}.txt" for beam in range(2) for background in range(6))

    assert {path.name for path in background_exports.iterdir()} == names
    for name in names:
        header, rows = read_curve(background_exports / name)
        assert header == ["E", "I"]
        np.testing.assert_array_equal(np.array(rows)[:, 0], range(14))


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
@pytest.mark.parametrize("background", range(6))
def test_export_associates_each_background_with_its_beam(background_exports, beam, background):
    intensity = read_background_intensity(background_exports / f"curvebeam_{beam}bkgd_{background}.txt")
    expected = np.zeros(14)
    expected[beam * 6 + background] = 1
    # Remove only total amplitude so ownership is independent of PHY-002.
    np.testing.assert_allclose(intensity / intensity.sum(), expected, rtol=0, atol=1e-12)


@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="PHY-008: automatic backgrounds are stored outside the frame"
)
def test_automatic_background_rejects_out_of_frame_windows(viewer):
    load_stack(viewer, "LEED", np.zeros((40, 40, 4), dtype=np.uint16))
    select_beam(viewer, 5, 5, radius=5)
    viewer.LEEDAutoBackgroundSelection2()

    assert viewer.LEEDBackgroundrects == []
