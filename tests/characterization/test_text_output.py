import csv

import pytest


def test_worker_exports_fractional_values_without_truncation(tmp_path, text_worker):
    path = tmp_path / "curve.txt"
    axis = [-0.1, 0, 0.1, 0.2]
    intensity = [6.5, 106.5, 206.5, 306.5]

    text_worker(name=str(path), elist=axis, ilist=intensity).output_to_Text()

    with path.open(newline="") as stream:
        rows = list(csv.reader(stream, delimiter="\t"))
    assert rows[0] == ["E", "I"]
    assert [[float(value) for value in row] for row in rows[1:]] == list(map(list, zip(axis, intensity)))


def test_worker_preserves_float64_precision(tmp_path, text_worker):
    path = tmp_path / "precise.txt"
    axis = [0.005, 0.015]
    intensity = [1 / 3, 1.0000000000000002]

    text_worker(name=str(path), elist=axis, ilist=intensity).output_to_Text()

    with path.open(newline="") as stream:
        rows = list(csv.reader(stream, delimiter="\t"))[1:]
    assert [[float(value) for value in row] for row in rows] == list(map(list, zip(axis, intensity)))


@pytest.mark.parametrize(
    "axis,intensity",
    [
        pytest.param(
            [0], [1, 2], id="extra-intensity",
            marks=pytest.mark.xfail(
                strict=True, raises=pytest.fail.Exception,
                reason="IO-003: extra intensity values are silently discarded",
            ),
        ),
        pytest.param(
            [0, 1], [1], id="missing-intensity",
            marks=pytest.mark.xfail(
                strict=True, raises=IndexError,
                reason="IO-003: missing intensity raises IndexError after writing a partial file",
            ),
        ),
        pytest.param(
            [], [], id="empty-curve",
            marks=pytest.mark.xfail(
                strict=True, raises=pytest.fail.Exception,
                reason="IO-003: an empty curve writes a header-only file",
            ),
        ),
    ],
)
def test_worker_rejects_unequal_or_empty_curves(tmp_path, text_worker, axis, intensity):
    with pytest.raises(ValueError):
        text_worker(name=str(tmp_path / "invalid.txt"), elist=axis, ilist=intensity).output_to_Text()
