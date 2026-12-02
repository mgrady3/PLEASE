import numpy as np
import pytest

from please.io.readers import read_image_data
from tests.fixtures.synthetic import PIXELS_16, write_image


@pytest.mark.parametrize("suffix", [".png", ".tiff"])
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="PHY-001: convert('L') clips 16-bit intensities to 255")
def test_package_image_reader_preserves_sixteen_bit_pixels(tmp_path, suffix):
    path = write_image(tmp_path / ("frame" + suffix), PIXELS_16)

    np.testing.assert_array_equal(read_image_data(str(path)), PIXELS_16)
