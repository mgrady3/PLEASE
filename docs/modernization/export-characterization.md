# Export and background characterization

Executed 2026-12-02 on the current environment and source revisions recorded in
[GUI characterization](gui-characterization.md). From the repository root,
after current-runtime setup:

```sh
uv run --locked python -m pytest tests/gui/test_exports.py -q -ra
```

Actual execution used `/tmp/please-current-verify-env/bin/python`: **4 passed,
8 xfailed**, 12 collected. Combined GUI/helper/fixture/retained checks:

```sh
python -m pytest tests/gui tests/characterization tests/scientific please/io/tests please/model/tests -q
```

Result: **95 passed, 44 xfailed**, 139 collected, no skips. The GUI selection
alone now contains **18 passed, 25 xfailed**. Ruff's default checks pass for
the added test files. Every expected failure was reproduced with its marker
disabled or before adding the marker; all markers are strict and narrow.

These tests use real Qt6 widgets, `Viewer.outputIV`, its real `WorkerThread`
objects and actual temporary text files. Only file-dialog choices are mocked.
Workers must finish within five seconds before parsing; a timeout is a test
failure, never an expected scientific failure. Python's CSV reader parses all
files independently. Plot settings and output smoothing are deliberately
opposite in the LEEM cases, with reflectivity enabled: files preserve raw
values or the once-smoothed hand-calculated ramp, never normalized display
values. Energy headers, fractional output, zero-based filenames and row counts
are checked.

For background association, two radius-five beam selections generate twelve
actual automatic background windows. Each window receives a distinct impulse
in frame `0..11` of an otherwise zero synthetic stack. The expected nonzero
frame identifies the window independently of the area scaling defect. This
checks ownership/order without treating incorrectly scaled intensity as the
scientific oracle. Separate fractional-mean tests assert the correct scaling.

| ID | Node under `tests/gui/test_exports.py` | Intended versus actual result | Owner |
| --- | --- | --- | --- |
| PHY-002 | `test_leed_export_uses_inclusive_fractional_mean` | A nine-pixel window with per-frame sums `[1,2,3,4]` yields `[1/9,2/9,3/9,4/9]`; actual file has `[.25,.5,.75,1]` | Phase 3 |
| PHY-002 | `test_leed_average_export_keeps_equal_beam_weight` | Equal-weight window means 1 and 3 average to 2 in `curve.txt`; actual file has 3.46875 | Phase 3 |
| PHY-006 | `test_time_export_uses_seconds_axis` (LEEM/LEED) | `[0,.25,.5,.75]`; actual `[-.1,0,.1,.2]` | Phases 3/4 |
| PHY-006 | `test_time_export_labels_time_header` (LEEM/LEED) | `t\tI`; actual `E\tI` | Phases 3/4 |
| PHY-008 | `test_export_associates_each_background_with_its_beam[1]` | Second beam's first background is the impulse in frame 6; actual is frame 1, from the first beam. First-beam association passes. | Phases 3/4 |
| PHY-008 | `test_automatic_background_rejects_out_of_frame_windows` | Reject an unbounded background layout for beam center `(5,5)`, radius 5, in a 40×40 frame; actual stores six windows including negative coordinates | Phase 4 |

The two-beam export produces the expected two beam files plus twelve background
files, each with twelve correctly ordered energy rows. The helper text-writer
checks separately prove float64/fractional serialization is preserved: the
mean defect arises before writing. These tests do not claim validation of
native file dialogs, cancellation, failed writes, all stale-selection states,
manual desktop operation or other operating systems. Those retain Phase 4/5
acceptance routes. Scientific algorithms are unchanged.
