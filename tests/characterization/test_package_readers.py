import hashlib

import numpy as np
import pytest
import yaml

from please.exceptions import UnsupportedDataType
from please.io.readers import read_image_data, read_raw_data
from tests.fixtures.synthetic import (
    PIXELS_8,
    PIXELS_16,
    REPOSITORY_ROOT,
    copy_sample_subset,
    sample_manifest,
    write_image,
    write_raw,
)


@pytest.mark.parametrize("bits,pixels", [(8, PIXELS_8), (16, PIXELS_16)])
@pytest.mark.parametrize("byteorder", ["L", "B"])
@pytest.mark.parametrize("header", [b"", b"opaque header\x00\xff"])
def test_raw_reader_preserves_every_pixel(tmp_path, bits, pixels, byteorder, header):
    path = write_raw(tmp_path / "frame.dat", pixels, bits=bits, byteorder=byteorder, header=header)

    actual = read_raw_data(str(path), 2, 3, bits, byteorder)

    np.testing.assert_array_equal(actual, pixels)
    assert actual.dtype.kind == "u"
    assert actual.dtype.itemsize == bits // 8


@pytest.mark.parametrize("bits", [8, 16])
@pytest.mark.parametrize("byteorder", ["L", "B"])
def test_raw_reader_keeps_declared_depth_for_all_zero_image(tmp_path, bits, byteorder):
    path = write_raw(tmp_path / "zero.dat", [[0, 0, 0], [0, 0, 0]], bits=bits, byteorder=byteorder)

    actual = read_raw_data(str(path), 2, 3, bits, byteorder)

    np.testing.assert_array_equal(actual, np.zeros((2, 3), dtype=np.uint16))
    assert actual.dtype.itemsize == bits // 8


@pytest.mark.parametrize("suffix", [".png", ".PNG", ".tiff", ".TIFF"])
def test_image_reader_preserves_eight_bit_pixels(tmp_path, suffix):
    path = write_image(tmp_path / ("frame" + suffix), PIXELS_8, bits=8)

    np.testing.assert_array_equal(read_image_data(str(path)), PIXELS_8)


@pytest.mark.parametrize("suffix", [".tif", ".jpg", ".jpeg", ".bmp"])
def test_package_reader_rejects_unlisted_image_suffixes(tmp_path, suffix):
    path = tmp_path / ("frame" + suffix)
    path.write_bytes(b"not inspected: suffix is rejected first")

    with pytest.raises(UnsupportedDataType):
        read_image_data(str(path))


def test_raw_reader_rejects_file_shorter_than_payload(tmp_path):
    path = tmp_path / "truncated.dat"
    path.write_bytes(b"\x00" * 11)

    with pytest.raises(ValueError, match="Image parameters do not match"):
        read_raw_data(str(path), 2, 3, 16, "L")


def test_opaque_header_cannot_validate_smaller_declared_dimensions(tmp_path):
    path = write_raw(tmp_path / "frame.dat", PIXELS_16)

    actual = read_raw_data(str(path), 1, 3, 16, "L")

    np.testing.assert_array_equal(actual, [[256, 4096, 65535]])


@pytest.mark.parametrize("sample", sample_manifest()["samples"], ids=lambda sample: sample["id"])
def test_repository_subset_loads_without_rewriting_source(tmp_path, monkeypatch, sample):
    original = REPOSITORY_ROOT / sample["configuration"]
    before = original.read_bytes()
    config_path = copy_sample_subset(sample, tmp_path / "sample")
    monkeypatch.chdir(tmp_path)
    config = yaml.safe_load(config_path.read_text())["Experiment"]

    assert config["Data Path"] == str(config_path.parent)
    assert config["Energy Parameters"] == sample["subset_energy"]
    for frame in sample["selected_frames"]:
        path = config_path.parent / frame["filename"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == frame["sha256"]
        actual = read_raw_data(
            str(path), sample["shape"][0], sample["shape"][1], sample["bits"], sample["byteorder"]
        )
        assert actual.shape == tuple(sample["shape"])
        assert [int(actual[row, column]) for row, column in sample["pixel_coordinates"]] == frame["pixels"]
    assert original.read_bytes() == before
