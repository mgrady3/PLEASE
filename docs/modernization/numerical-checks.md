# Numerical characterization evidence

Executed 2026-12-02 against Qt6 runtime source
`c279b9c5fac0c758562bbabdf53f6be742160f94` and fixture branch
`5914b5d3405556c94346310d345a8b3083f00301`. Production scientific calculations
are unchanged from `7c385ca53a1b7b1caac6b6c53aeff1ebd75eb0f5`. These tests supplement the
[portable fixture record](fixtures.md); this record does not claim desktop or
Phase 1 acceptance.

## Executed directed-line checks

The isolated current environment used CPython 3.15.2, NumPy 2.5.5 and pytest
9.2.0. From the repository root:

```sh
python -m pytest tests/scientific/test_lines.py -q -ra
```

Actual execution used `/tmp/please-current-env/bin/python` and yielded **12
passed, 2 xfailed**. No Qt binding or display is needed for this selection.
The passing cases cover all eight octants, positive horizontal/vertical lines,
same-point selection and frame-edge endpoints. Expected coordinate lists are
written by hand, with no second implementation of Bresenham as the oracle.

`PHY-003` was reproduced before adding its strict, `AssertionError`-only
expected-failure marker. The production `source.bline.bline` returned `[(3,1)]`
for `(3,1)` to `(0,1)`, and `[(1,3)]` for `(1,3)` to `(1,0)`. Each expected
answer contains all four pixels in click order. The two parameterizations of
`test_reverse_axis_line_includes_every_pixel` assert those intended answers;
an unexpected pass fails the suite and requires review.

## Executed crop, smoothing and text-writer checks

The current environment adds PyQt6/Qt 6.12.1, Pillow 13.0.0, PyYAML 6.0.4
and Traits 7.3.0. Setup is the current-runtime `uv sync --locked` from the
repository root; no display is needed for these direct helper/worker calls.
The execution used `/tmp/please-current-verify-env/bin/python`:

```sh
python -m pytest tests/characterization tests/scientific please/io/tests please/model/tests -q -ra
```

Result: **77 passed, 19 xfailed**, 96 collected, no skips or runtime-blocked
cases in this selection. The additions alone report **39 passed, 17 xfailed**.
Every expected failure below was first observed unmarked. Markers are strict
and restricted to the observed exception type; import/setup failures are not
accepted as numerical evidence. Full desktop tests belong to a separate suite.

| Defect | Executed node(s) | Intended versus observed | Owner |
| --- | --- | --- | --- |
| PHY-003 | `test_lines.py::test_reverse_axis_line_includes_every_pixel` (2 cases) | Four ordered pixels versus only the start | Phase 3 |
| PHY-009 | `test_smoothing.py::test_smoothing_rejects_invalid_parameters` (6 cases) | Explicit validation error versus `None` for too-small/boolean length or unknown window, an empty array for a two-sample curve at length four, and nonfinite arrays for NaN/inf input | Phase 3 |
| PHY-010 | `test_crops.py::test_single_pixel_rectangle_is_valid` (2 cases) | Matching inclusive corners versus `None` | Phase 3 |
| PHY-010 | `test_crops.py::test_crop_rejects_out_of_frame_bounds` (4 cases) | Reject each invalid row/column boundary versus silently empty or clipped slices | Phase 3 |
| IO-003 | `test_text_output.py::test_worker_rejects_unequal_or_empty_curves` (3 cases) | Reject unequal/zero lengths versus discard extra intensities, raise `IndexError` after partially writing missing intensities, or write a header-only empty curve | Phase 3 |

`test_lines.py`, `test_smoothing.py` and `test_crops.py` live under
`tests/scientific/`; `test_text_output.py` lives under `tests/characterization/`.
The existing two `PHY-001` image-precision xfails belong to the fixture branch.
The text worker preserves fractional and float64 precision in equal-length
curves; the tests do not attribute integer truncation to the file writer.

Smoothing expectations use length-four hand weights. Flat has four weights
`1/4`; Hanning and Bartlett have `[0,1/2,1/2,0]`; Blackman differs only by
floating roundoff at its zero endpoints; Hamming has
`[4/85,77/170,77/170,4/85]`. For the ramp `[0,1,2,3,4,5]`, independently
extended samples are `[3,2,1,0,1,2,3,4,5,5,4,3]`. The six output windows start
at indices 1 through 6. Explicit ramp and impulse answers in the tests check
alignment, both endpoints and length; they do not call production smoothing to
generate expected values. Float comparisons use `rtol=1e-12, atol=1e-12`.

Cropping checks use the fixture `D[row,column,frame]=100*frame+10*row+column`,
with shape `(3,4,4)`. Text output is read independently with Python's CSV
parser and converted back to numbers, including fractional means and values
that require float64 precision.
