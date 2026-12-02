import numpy as np
import pytest

from please.io.readers import read_image_data
from source.LEEMFUNCTIONS import read_img
from tests.fixtures.synthetic import write_image


@pytest.fixture(params=[".png", ".tiff"], ids=["png16", "tiff16"])
def zero_image(tmp_path, request):
    pixels = [[0, 0, 0], [0, 0, 0]]
    path = write_image(tmp_path / ("zeros" + request.param), pixels, bits=16)
    return path, np.array(pixels, dtype=np.uint16)


@pytest.mark.parametrize("reader", [read_image_data, read_img], ids=["package", "legacy"])
def test_zero_image_preserves_values(zero_image, reader):
    path, expected = zero_image

    np.testing.assert_array_equal(reader(str(path)), expected)


@pytest.mark.parametrize(
    "reader",
    [
        pytest.param(
            read_image_data,
            id="package",
            marks=pytest.mark.xfail(
                strict=True,
                raises=AssertionError,
                reason="PHY-001: convert('L') reduces declared uint16 to uint8",
            ),
        ),
        pytest.param(
            read_img,
            id="legacy",
            marks=pytest.mark.xfail(
                strict=True,
                raises=AssertionError,
                reason="IO-004: a zero maximum incorrectly selects uint64",
            ),
        ),
    ],
)
def test_zero_image_preserves_declared_dtype(zero_image, reader):
    path, expected = zero_image

    assert reader(str(path)).dtype == expected.dtype
