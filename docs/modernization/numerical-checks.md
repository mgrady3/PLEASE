# Numerical characterization evidence

Work in progress, 2026-12-02. Production calculations are unchanged from
`7c385ca53a1b7b1caac6b6c53aeff1ebd75eb0f5`. These tests supplement the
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

## Prepared checks awaiting the Qt6 source prerequisite

The crop, smoothing and direct text-writer tests are prepared but **not yet
executed**. Their original production modules import the old Qt binding. They
must run against the separate current-runtime/Qt6 source migration, using the
current isolated environment; no old Qt environment or import shim is allowed.
Unreproduced intended-validation assertions are deliberately not marked xfail.
This branch is not ready for publication until those tests execute and this
record is reconciled with their outcomes.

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

Pending defect IDs reserved for observed outcomes are `PHY-009` (smoothing
validation), `PHY-010` (degenerate/out-of-frame crops) and `IO-003` (text-writer
length validation). These reservations are not claims of reproduction.
