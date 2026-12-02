import numpy as np
import pytest

from tests.fixtures.synthetic import asymmetric_stack


@pytest.mark.parametrize(
    "first,second",
    [((1, 0), (2, 1)), ((2, 1), (1, 0)), ((1, 1), (2, 0)), ((2, 0), (1, 1))],
)
def test_rectangle_corner_order_is_independent_of_click_order(legacy_functions, first, second):
    assert legacy_functions.getRectCorners(first, second) == ((1, 0), (2, 1))


def test_crop_includes_both_endpoints(legacy_functions):
    crop = legacy_functions.crop_images(asymmetric_stack(), [(0, 1), (1, 2)])

    np.testing.assert_array_equal(crop.sum(axis=(0, 1)), [26, 426, 826, 1226])


def test_single_pixel_crop_preserves_frame_order(legacy_functions):
    crop = legacy_functions.crop_images(asymmetric_stack(), [(2, 3), (2, 3)])

    np.testing.assert_array_equal(crop, [[[23, 123, 223, 323]]])


def test_full_frame_crop_includes_every_pixel(legacy_functions):
    crop = legacy_functions.crop_images(asymmetric_stack(), [(0, 0), (2, 3)])

    np.testing.assert_array_equal(crop.sum(axis=(0, 1)), [138, 1338, 2538, 3738])


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="PHY-010: single-pixel rectangle corners return None")
@pytest.mark.parametrize("point", [(0, 0), (2, 1)])
def test_single_pixel_rectangle_is_valid(legacy_functions, point):
    assert legacy_functions.getRectCorners(point, point) == (point, point)


@pytest.mark.xfail(
    strict=True,
    raises=pytest.fail.Exception,
    reason="PHY-010: crop bounds silently wrap or clip instead of being rejected",
)
@pytest.mark.parametrize(
    "corners",
    [[(-1, 0), (1, 2)], [(0, -1), (1, 2)], [(0, 0), (3, 2)], [(0, 0), (1, 4)]],
    ids=["negative-row", "negative-column", "past-last-row", "past-last-column"],
)
def test_crop_rejects_out_of_frame_bounds(legacy_functions, corners):
    with pytest.raises(ValueError):
        legacy_functions.crop_images(asymmetric_stack(), corners)
