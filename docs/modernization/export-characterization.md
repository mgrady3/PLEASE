# Export and background characterization

Executed 2026-12-02 on the current environment and source revisions recorded in
[GUI characterization](gui-characterization.md). From the repository root,
after current-runtime setup:

```sh
uv run --locked python -m pytest tests/gui/test_exports.py -q -ra
```

Original execution used `/tmp/please-current-verify-env/bin/python`: **4 passed,
8 xfailed**, 12 collected. Combined GUI/helper/fixture/retained checks:

```sh
python -m pytest tests/gui tests/characterization tests/scientific please/io/tests please/model/tests -q
```

Result: **95 passed, 44 xfailed**, 139 collected, no skips. That GUI selection
alone contained **18 passed, 25 xfailed**. Ruff's default checks pass for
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

The original background fixture painted production-returned centers and checked
only nonzero indices. It has been replaced by the independent fixture below;
the original counts above are historical, not the current suite total.

| ID | Node under `tests/gui/test_exports.py` | Intended versus actual result | Owner |
| --- | --- | --- | --- |
| PHY-002 | `test_leed_export_uses_inclusive_fractional_mean` | A nine-pixel window with per-frame sums `[1,2,3,4]` yields `[1/9,2/9,3/9,4/9]`; actual file has `[.25,.5,.75,1]` | Phase 3 |
| PHY-002 | `test_leed_average_export_keeps_equal_beam_weight` | Equal-weight window means 1 and 3 average to 2 in `curve.txt`; actual file has 3.46875 | Phase 3 |
| PHY-006 | `test_time_export_uses_seconds_axis` (LEEM/LEED) | `[0,.25,.5,.75]`; actual `[-.1,0,.1,.2]` | Phases 3/4 |
| PHY-006 | `test_time_export_labels_time_header` (LEEM/LEED) | `t\tI`; actual `E\tI` | Phases 3/4 |
| PHY-008 | `test_export_associates_each_background_with_its_beam[k-1]`, k=0..5 | Second beam's first background is the impulse in frame 6; actual is frame 1, from the first beam. First-beam association passes. | Phases 3/4 |
| PHY-008 | `test_automatic_background_rejects_out_of_frame_windows` | Reject an unbounded background layout for beam center `(5,5)`, radius 5, in a 40×40 frame; actual stores six windows including negative coordinates | Phase 4 |

The two-beam export produces the expected two beam files plus twelve background
files, each with fourteen correctly ordered energy rows. The helper text-writer
checks separately prove float64/fractional serialization is preserved: the
mean defect arises before writing. These tests do not claim validation of
native file dialogs, cancellation, failed writes, all stale-selection states,
manual desktop operation or other operating systems. Those retain Phase 4/5
acceptance routes. Scientific algorithms are unchanged.

## Independent background export oracle audit

Executed 2026-12-02 on base `e8d4aca46584649cd80c2b18e666052b7903bd64`
using `/tmp/please-current-verify-env/bin/python` in an isolated checkout.
The contract consulted was `25e7765` (SC-EXTRACT and SC-EXPORT); production
algorithms are unchanged. This closes the independent-value gap in Phase 1's
export case, not the scientific defects or full Phase 1 acceptance.

Fixture identity: a zero-filled uint16 `(160,200,14)` stack, energy `0..13`,
no smoothing, beam centers `(column,row)=(50,80),(130,80)`, radius 5.
Background radius is 1, with distance `5+10+1=16` and angle
`pi/2+k*pi/3`. Hand-calculated, truncated nonnegative coordinates are:

| Beam | Ordered background centers (column,row) |
| --- | --- |
| Left | `(50,96),(36,88),(36,72),(50,64),(63,72),(63,88)` |
| Right | `(130,96),(116,88),(116,72),(130,64),(143,72),(143,88)` |

The fixture writes only the center pixel of background j in frame j to j+1
(j=0..11). Beam centers receive 13 in frame 12 and 14 in frame 13.
Every other pixel is zero. These literals construct the data before invoking
selection. Actual centers and radii must match the literals in fixture setup.
The initial audit used assertions here, which pytest's `raises=AssertionError`
xfail also catches during setup. Review reproduced this masking defect. The
corrected fixture uses `pytest.fail` for geometry/radius mismatches, whose
exception does not match the scientific xfail allowance. Parsed header, exact
fourteen-row/two-column shape and literal energy-axis prerequisites likewise
use `pytest.fail`; only the intensity comparison raises `AssertionError`.
Neither image values nor expected curves use production-returned geometry.

`test_background_export_every_intensity[position-window]` has positions
`left,right` and windows `beam,0,1,2,3,4,5` (14 nodes). Each exports one beam
and six backgrounds through real Viewer/WorkerThread calls. Selecting the
right beam alone avoids conflating its amplitude with the two-beam association
defect. CSV parsing checks the header, exact row/column count and energy axis
before comparing all fourteen intensities with `rtol=atol=1e-12`;
expected intensities are zero except:

| Export | Nonzero frame | Intended intensity | Actual intensity | ID |
| --- | --- | --- | --- | --- |
| Left beam | 12 | 13/121 | 0.13 | PHY-002 |
| Right beam | 13 | 14/121 | 0.14 | PHY-002 |
| Left background k=0..5 | k | (k+1)/9 | (k+1)/4: .25,.5,.75,1,1.25,1.5 | PHY-002 |
| Right background k=0..5 | 6+k | (7+k)/9 | (7+k)/4: 1.75,2,2.25,2.5,2.75,3 | PHY-002 |

`test_export_associates_each_background_with_its_beam[k-beam]` has twelve
nodes. It compares every normalized intensity sample with an independent
unit impulse, factoring out only amplitude to isolate PHY-008. Beam 0's
six cases pass. Beam 1's six cases strictly xfail: expected frames 6..11,
actual frames 1..6 respectively. Actual raw amplitudes are
`.5,.75,1,1.25,1.5,1.75`, respectively. Intended raw amplitudes are
`7/9,8/9,1,10/9,11/9,12/9`. The separate single-beam cases above establish
amplitude correctness expectations without accepting legacy scaling.
The filenames/header/axis case separately checks all fourteen two-beam files.

Verification from repository root, using the Python executable above:

| Command arguments after `python -m pytest` | Result |
| --- | --- |
| `tests/gui/test_exports.py -q` | 36 collected: 9 passed, 27 xfailed |
| `tests/gui/test_exports.py -k 'every_intensity or associates' --runxfail -q` | 26 selected: 6 passed, 20 failed, 10 deselected; all 14 amplitude and six second-beam association assertions reproduced |
| `tests/gui -q` | 67 collected: 23 passed, 44 xfailed |

No skips, collection errors or unexpected failures in the marked runs.
`ruff check tests/gui/test_exports.py` and `git diff --check` pass. The existing
AGENTS.md GUI command and prerequisites are unchanged. PHY-002 remains owned
by Phase 3; PHY-008 remains owned by Phases 3/4.

### Prerequisite mutation verification

Review of initial audit commit `2954ee4` exposed an xfail-masking defect:
changing the first background center only when the right beam was selected
alone from `(130,96)` to `(131,96)` still produced 9 passes and 27 xfails.
The seven right-beam cases incorrectly reported setup assertions as PHY-002.
The correction above leaves the scientific expectations unchanged.

On 2026-12-02 an ephemeral pytest plugin repeated that mutation through a
wrapper around `Viewer.LEEDAutoBackgroundSelection2`, conditional on
`viewer.LEEDclickpos == [(130,80)]`. A second variant replaced only its first
background radius with 2. Three parser-boundary variants wrapped `read_curve`
under the same condition: header `['t','I']`, first energy value `0.5`, or
removal of the final row. They do not alter fixture or expected values.
Each variant ran the entire `tests/gui/test_exports.py -q` selection:

| Mutation | Corrected result |
| --- | --- |
| First right-only center `(131,96)` | 9 passed, 20 xfailed, 7 setup errors |
| First right-only background radius 2 | 9 passed, 20 xfailed, 7 setup errors |
| Right-only file header | 7 failed, 9 passed, 20 xfailed |
| Right-only first energy sample | 7 failed, 9 passed, 20 xfailed |
| Right-only missing final row | 7 failed, 9 passed, 20 xfailed |

Every variant exited nonzero; none converted a prerequisite regression into
PHY-002. The plugin was temporary and is not part of the suite. The normal
exports selection still gives 9 passed/27 xfailed, and the unmarked focused
selection still gives 6 passed/20 failed/10 deselected as recorded above.
