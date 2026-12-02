import numpy as np
import pytest

from source.LEEMFUNCTIONS import get_img_array, process_LEEM_Data, read_img
from tests.fixtures.synthetic import PIXELS_8, PIXELS_16, write_image, write_raw


@pytest.mark.parametrize("suffix", [".png", ".tif", ".tiff"])
@pytest.mark.xfail(strict=True, raises=AssertionError, reason="PHY-001: legacy convert('L') clips 16-bit pixels to 255")
def test_legacy_image_reader_preserves_sixteen_bit_pixels(tmp_path, suffix):
    path = write_image(tmp_path / ("frame" + suffix), PIXELS_16)

    np.testing.assert_array_equal(read_img(str(path)), PIXELS_16)


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="IO-004: a zero maximum incorrectly selects uint64")
def test_legacy_zero_image_keeps_unsigned_eight_bit_dtype(tmp_path):
    path = write_image(tmp_path / "zeros.png", [[0, 0, 0], [0, 0, 0]], bits=8)

    assert read_img(str(path)).dtype == np.dtype("uint8")


@pytest.mark.xfail(strict=True, raises=IndexError, reason="IO-001: the raw stack filter excludes uppercase .DAT")
def test_legacy_raw_stack_accepts_uppercase_dat_suffix(tmp_path):
    write_raw(tmp_path / "frame.DAT", PIXELS_16)

    actual = process_LEEM_Data(str(tmp_path), ht=2, wd=3, bits=16, byte="L")

    np.testing.assert_array_equal(actual[:, :, 0], PIXELS_16)


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="IO-001: the image stack filter is case sensitive")
def test_legacy_image_stack_accepts_case_variant_suffix(tmp_path):
    write_image(tmp_path / "frame.PNG", PIXELS_8, bits=8)

    actual = get_img_array(str(tmp_path), ext=".png")

    assert actual is not None
    np.testing.assert_array_equal(actual[:, :, 0], PIXELS_8)


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="IO-001: hidden image files enter the frame stack")
def test_legacy_image_stack_excludes_hidden_frames(tmp_path):
    write_image(tmp_path / ".hidden.png", [[50]], bits=8)
    write_image(tmp_path / "frame.png", [[10]], bits=8)

    np.testing.assert_array_equal(get_img_array(str(tmp_path), ext=".png"), [[[10]]])
