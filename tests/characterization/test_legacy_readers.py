import numpy as np
import pytest
from PIL import Image

from source.LEEMFUNCTIONS import get_img_array, process_LEEM_Data, read_img
from tests.fixtures.synthetic import PIXELS_8, PIXELS_16, asymmetric_stack, write_image, write_raw


@pytest.mark.parametrize("bits,pixels", [(8, PIXELS_8), (16, PIXELS_16)])
@pytest.mark.parametrize("byteorder", ["L", "B"])
@pytest.mark.parametrize("header", [b"", b"opaque header\x00\xff"])
def test_legacy_raw_reader_preserves_pixels(tmp_path, bits, pixels, byteorder, header):
    write_raw(tmp_path / "frame.dat", pixels, bits=bits, byteorder=byteorder, header=header)

    actual = process_LEEM_Data(str(tmp_path), ht=2, wd=3, bits=bits, byte=byteorder)

    np.testing.assert_array_equal(actual[:, :, 0], pixels)
    assert actual.dtype.kind == "u"
    assert actual.dtype.itemsize == bits // 8


@pytest.mark.parametrize("bits", [8, 16])
@pytest.mark.parametrize("byteorder", ["L", "B"])
def test_legacy_raw_zero_image_keeps_declared_depth(tmp_path, bits, byteorder):
    write_raw(tmp_path / "frame.dat", [[0, 0, 0], [0, 0, 0]], bits=bits, byteorder=byteorder)

    actual = process_LEEM_Data(str(tmp_path), ht=2, wd=3, bits=bits, byte=byteorder)

    np.testing.assert_array_equal(actual, np.zeros((2, 3, 1)))
    assert actual.dtype.itemsize == bits // 8


def test_legacy_raw_stack_preserves_non_square_coordinates(tmp_path):
    expected = asymmetric_stack()
    for frame in range(4):
        write_raw(tmp_path / f"frame{frame:03}.dat", expected[:, :, frame])
    write_raw(tmp_path / ".hidden.dat", [[999]])
    (tmp_path / "png").mkdir()

    actual = process_LEEM_Data(str(tmp_path), ht=3, wd=4, bits=16, byte="L")

    np.testing.assert_array_equal(actual, expected)
    np.testing.assert_array_equal(actual[2, 3], [23, 123, 223, 323])


def test_legacy_raw_stack_uses_lexical_filename_order(tmp_path):
    for name, value in [("frame2.dat", 200), ("frame10.dat", 1000), ("frame1.dat", 100)]:
        write_raw(tmp_path / name, [[value]])

    actual = process_LEEM_Data(str(tmp_path), ht=1, wd=1, bits=16, byte="L")

    np.testing.assert_array_equal(actual[0, 0], [100, 1000, 200])


@pytest.mark.parametrize("bits", [8, 16])
def test_legacy_raw_reader_rejects_short_payload(tmp_path, bits):
    (tmp_path / "short.dat").write_bytes(b"\x00" * (6 * bits // 8 - 1))

    with pytest.raises(ValueError):
        process_LEEM_Data(str(tmp_path), ht=2, wd=3, bits=bits, byte="L")


def test_legacy_raw_header_inference_cannot_validate_smaller_dimensions(tmp_path):
    write_raw(tmp_path / "frame.dat", PIXELS_16)

    actual = process_LEEM_Data(str(tmp_path), ht=1, wd=3, bits=16, byte="L")

    np.testing.assert_array_equal(actual[:, :, 0], [[256, 4096, 65535]])


def test_legacy_empty_raw_directory_raises_index_error(tmp_path):
    with pytest.raises(IndexError):
        process_LEEM_Data(str(tmp_path), ht=2, wd=3, bits=16, byte="L")


@pytest.mark.parametrize("suffix", [".png", ".PNG", ".tif", ".tiff", ".TIFF"])
def test_legacy_image_reader_preserves_eight_bit_values(tmp_path, suffix):
    path = write_image(tmp_path / ("frame" + suffix), PIXELS_8, bits=8)

    np.testing.assert_array_equal(read_img(str(path)), PIXELS_8)


@pytest.mark.parametrize("suffix", [".jpg", ".jpeg", ".JPG"])
def test_legacy_image_reader_accepts_jpeg(tmp_path, suffix):
    path = tmp_path / ("constant" + suffix)
    Image.new("L", (3, 2), color=100).save(path)

    np.testing.assert_array_equal(read_img(str(path)), [[100, 100, 100], [100, 100, 100]])


def test_legacy_color_image_uses_luma_conversion(tmp_path):
    path = tmp_path / "colors.png"
    Image.fromarray(np.array([[[255, 0, 0], [0, 255, 0], [0, 0, 255]]], dtype=np.uint8)).save(path)

    np.testing.assert_array_equal(read_img(str(path)), [[76, 150, 29]])


@pytest.mark.parametrize("stored,requested", [(".tif", ".tiff"), (".tiff", ".tif")])
def test_legacy_image_stack_falls_back_between_tiff_suffixes(tmp_path, stored, requested):
    write_image(tmp_path / ("frame" + stored), PIXELS_8, bits=8)

    actual = get_img_array(str(tmp_path), ext=requested)

    np.testing.assert_array_equal(actual[:, :, 0], PIXELS_8)


def test_legacy_image_stack_uses_lexical_order(tmp_path):
    for name, value in [("frame2.png", 2), ("frame10.png", 10), ("frame1.png", 1)]:
        write_image(tmp_path / name, [[value]], bits=8)

    np.testing.assert_array_equal(get_img_array(str(tmp_path), ext=".png")[0, 0], [1, 10, 2])


def test_legacy_image_stack_rejects_mismatched_shapes(tmp_path):
    write_image(tmp_path / "frame0.png", [[1, 2]], bits=8)
    write_image(tmp_path / "frame1.png", [[1], [2]], bits=8)

    with pytest.raises(ValueError):
        get_img_array(str(tmp_path), ext=".png")


def test_legacy_empty_image_directory_returns_none(tmp_path):
    assert get_img_array(str(tmp_path), ext=".png") is None
