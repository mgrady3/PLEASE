# Offscreen scientific workflow checks

Executed 2026-12-02 on CPython 3.15.2, NumPy 2.5.5, PyQt6/Qt 6.12.1,
pyqtgraph 0.14.0 and pytest 9.2.0. Runtime source is
`c279b9c5fac0c758562bbabdf53f6be742160f94`; the scientific expressions remain
unchanged from `7c385ca53a1b7b1caac6b6c53aeff1ebd75eb0f5`.

After the current-runtime `uv sync --locked`, run from the repository root:

```sh
uv run --locked python -m pytest tests/gui -q -ra
```

The core plot/navigation selection recorded **14 passed, 17 xfailed**. With
the [export/background checks](export-characterization.md), the current GUI
selection reports **18 passed, 25 xfailed**, 43 collected, no skips, using
`/tmp/please-current-verify-env/bin/python`. Ruff's default checks pass for
the added test files. The fixtures select Qt's `offscreen`
platform before creating the application, so a display server is unnecessary.
The plugin's `propagateSizeHints` warning does not fail these checks.

## What is exercised

Tests create a real `Viewer`, its pyqtgraph plots and image objects. They feed
small arrays through the existing data-retrieval and image-update methods, then
call actual selection, extraction, transform and navigation handlers. Mouse
inputs carry scene coordinates obtained from the real image transform and real
Qt button values; navigation uses `QKeyEvent`. No production algorithm, plot
object or scientific result is replaced by a mock. Assertions read plotted
curves and displayed image arrays rather than internal caches.

The asymmetric `(3,4,4)` fixture comes from `tests/fixtures/synthetic.py`:
`D[row,column,frame]=100*frame+10*row+column`. Point `(2,3)` must produce
`[23,123,223,323]`; the fixed-frame line at row 1 and frame 2 must produce
`[210,211,212,213]` on sample indices `[0,1,2,3]`. These pass, as do all four
LEED edge rejections, clear/undo selection behavior, ordinary energy axes,
LEEM hover time axes, positive normalization and smoothing-setting changes.

Float intensity expectations use `rtol=1e-12, atol=1e-12`; axes use `rtol=0,
atol=1e-12`. Pixel values and ordering are exact. Expected values come from
fixture construction and hand calculation, including the independent smoothing
weights in [numerical-checks.md](numerical-checks.md).

## Reproduced defects

All cases below failed unmarked before receiving strict expected-failure
markers. Markers accept only the observed assertion/validation failure type;
runtime import errors and worker timeouts are not scientific xfails. An
unexpected pass requires review. Node names below live under `tests/gui/`.

| ID | Reproduction node | Intended versus actual result | Owner |
| --- | --- | --- | --- |
| PHY-002 | `test_extraction.py::test_rectangle_mean_counts_inclusive_pixels` (forward/reverse) | Inclusive rows 0–1, columns 1–2 mean `[6.5,106.5,206.5,306.5]`; actual `[26,426,826,1226]` | Phase 3 |
| PHY-002 | `test_extraction.py::test_leed_mean_counts_all_nine_pixels` | Radius-one 3×3 ones mean 1; actual 2.25 | Phase 3 |
| PHY-002 | `test_extraction.py::test_leed_average_weights_beam_means_equally` | Equal-weight means of a 3×3 ones window and 5×5 threes window average to 2; actual 3.46875 | Phase 3 |
| PHY-004 | `test_axes.py::test_energy_axis_preserves_small_steps` (LEEM/LEED) | `[0,.005,.010,.015]`; actual `[0,.01,.01,.01]` | Phase 3 |
| PHY-004 | `test_axes.py::test_energy_axis_rejects_metadata_count_mismatch` (LEEM/LEED) | Reject four frames with min −.1, step .1 and max 10; actual accepts and ignores max | Phase 3 |
| PHY-006 | `test_axes.py::test_pinned_point_uses_time_axis`; `test_leed_extraction_uses_time_axis` (beam/average) | Time `[0,.25,.5,.75]`; actual energy `[-.1,0,.1,.2]` | Phases 3/4 |
| PHY-006 | `test_axes.py::test_initial_leed_time_title_has_seconds` | Initial time title ends `0.0 s`; actual `-0.1 eV` | Phase 4 |
| PHY-005 | `test_transforms.py::test_repeated_smoothed_hover_keeps_fractional_values` | Ramp smoothing `[1,1,1.5,2.5,3.5,4.25]`; second hover `[1,1,1,2,3,4]` | Phases 3/4 |
| PHY-007 | `test_transforms.py::test_zero_reflectivity_is_finite_zero` | Zero curve stays finite zero; actual all NaN | Phase 3 |
| PHY-007 | `test_transforms.py::test_reflectivity_toggle_invalidates_smoothed_hover` | Constant-ten curve becomes ones after enabling reflectivity; actual remains tens | Phase 4 |
| NAV-001 | `test_axes.py::test_navigation_displays_the_last_frame` (LEEM/LEED) | Third right arrow shows frame 3; actual still shows frame 2 while index/title advance | Phase 4 |

These are scientific and narrowly scoped desktop regressions, not hands-on
acceptance of all menus or supported platforms. File loading/configuration,
actual desktop screenshots, load/performance evidence and platform acceptance
retain their separate baseline and phase-owned routes. No numerical correction
is made by this test-only change.
