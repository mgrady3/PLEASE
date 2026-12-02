import pytest

from source.bline import bline


@pytest.mark.parametrize(
    "start,end,expected",
    [
        ((0, 1), (3, 1), [(0, 1), (1, 1), (2, 1), (3, 1)]),
        ((1, 0), (1, 3), [(1, 0), (1, 1), (1, 2), (1, 3)]),
        ((2, 2), (2, 2), [(2, 2)]),
        ((0, 0), (3, 2), [(0, 0), (1, 1), (2, 1), (3, 2)]),
        ((3, 3), (6, 4), [(3, 3), (4, 3), (5, 4), (6, 4)]),
        ((3, 3), (4, 6), [(3, 3), (3, 4), (4, 5), (4, 6)]),
        ((3, 3), (2, 6), [(3, 3), (3, 4), (2, 5), (2, 6)]),
        ((3, 3), (0, 4), [(3, 3), (2, 3), (1, 4), (0, 4)]),
        ((3, 3), (0, 2), [(3, 3), (2, 3), (1, 2), (0, 2)]),
        ((3, 3), (2, 0), [(3, 3), (3, 2), (2, 1), (2, 0)]),
        ((3, 3), (4, 0), [(3, 3), (3, 2), (4, 1), (4, 0)]),
        ((3, 3), (6, 2), [(3, 3), (4, 3), (5, 2), (6, 2)]),
    ],
)
def test_line_includes_directed_endpoints_in_every_octant(start, end, expected):
    assert bline(*start, *end) == expected


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="PHY-003: reverse axis lines return only their start")
@pytest.mark.parametrize(
    "start,end,expected",
    [
        ((3, 1), (0, 1), [(3, 1), (2, 1), (1, 1), (0, 1)]),
        ((1, 3), (1, 0), [(1, 3), (1, 2), (1, 1), (1, 0)]),
    ],
)
def test_reverse_axis_line_includes_every_pixel(start, end, expected):
    assert bline(*start, *end) == expected
