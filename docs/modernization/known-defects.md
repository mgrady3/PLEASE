# Known defects and investigation ledger

Recorded 2026-12-02 for source revision
`7c385ca53a1b7b1caac6b6c53aeff1ebd75eb0f5`. Entries distinguish **static
inspection/hand calculations** from the executed evidence summarized below.
Proposed reproduction routes are not claimed test commands or successful
application runs. Execution records identify their own current Qt6 runtime and
test revisions; the production scientific calculations remain unchanged.
The [scientific contract](scientific-contract.md) defines the intended rules.

| ID | Source location and affected workflow | Intended versus source-predicted result | Reproduction/remediation route | Status; owner |
| --- | --- | --- | --- | --- |
| PHY-001 | `source/LEEMFUNCTIONS.py:read_img`; `please/io/readers.py:read_image_data`; LOAD-*-IMG | uint16 `[256,4096,65535]` retained versus package-reader output `[255,255,255]` | Executed package TIFF/PNG nodes below; legacy-reader reproduction remains pending; preserve native unsigned grayscale precision | Reproduced package precision defect, legacy path static; Phase 3 |
| PHY-002 | `Viewer.extractLEEMWindows`, `processLEEDIV`, `averageLEEDIV`, `outputIV`; LEEM-REGION/LEED-EXTRACT/AVERAGE/OUT | Inclusive 3×3 ones mean 1 versus hand-predicted 9/4=2.25 | Invoke actual callable extraction with controlled plot/output sink; asymmetric rectangle verifies 6.5 mean, then correct denominator to included pixel count | Hand-predicted area defect; Phase 3 |
| PHY-003 | `source/bline.py:bline`; LEEM-LINE | Reverse horizontal `(3,1)`→`(0,1)` must include four points; actual `[(3,1)]`; vertical `(1,3)`→`(1,0)` actual `[(1,3)]` | Executed reverse-line nodes below; valid directions, all octants and same-point checks pass; fix signed bounds without changing diagonal tie rule | Reproduced line-direction defect; Phase 3 |
| PHY-004 | `Viewer.update_LEEM_img_after_load/update_LEED_img_after_load`; AXIS-ENERGY | Min 0, step .005 yields `[0,.005,.01,.015]` versus recursively rounded values; max/count not validated | Invoke axis-building callable at .005 step, compare independent arithmetic; add count mismatch fixture; replace cumulative rounding | Static axis defect; Phase 3 |
| PHY-005 | `Viewer.retrieve_LEEM_data`, `handleLEEMMouseMoved`; LEEM-HOVER | Repeated hover returns identical float64 smoothed values versus `dat3ds=data.copy()` retaining integer dtype and truncating cache assignment | Use uint16 ramp with fractional smoothing result, hover twice; inspect plotted values rather than cache internals; export fractional means separately to avoid assuming its writer truncates | Static hover cache precision risk; Phases 3/4 |
| PHY-006 | `Viewer.handleLEEMClick`, `outputIV`, `processLEEDIV`, `averageLEEDIV`, `load_LEED_experiment`, `update_LEED_img_after_load`; AXIS-TIME-* | Same time samples in all existing time plots/files versus energy arrays and stale LEED time flag | Time step .25 versus distinct energy axis; inspect each plot/file/title, then reload energy data; consistently select/reset axes | Static time-axis defect; Phases 3/4 |
| PHY-007 | `Viewer.handleLEEMMouseMoved`, `toggleReflectivity`; TRANS-NORMALIZE | Zeros normalize to finite zeros; toggles recompute display versus divide-by-zero and reused old smoothing cache | Actual hover path with zeros and `[2,4,1]`; toggle normalization after cache population; compare plotted values | Static normalization/cache risks; Phases 3/4 |
| PHY-008 | `Viewer.LEEDAutoBackgroundSelection2`, `processLEEDIV`, `outputIV`, `undoLEEDSelection`; LEED-BACKGROUND/UNDO/OUT | Each beam owns six bounded background windows versus missing edge checks, repeated plotting, export slice `[beam_idx:beam_idx+6]` | Two beams with 12 distinct background values, edge beam and undo; independently parse all files and match IDs; use grouped associations and validate all windows before commit | Static association/boundary defect; Phases 3/4 |
| CFG-001 | `source/experiment.py:Experiment.fromFile`; CFG-LOAD | Safe configuration load versus `yaml.load(f)` without explicit loader | Record installed PyYAML behavior with exact exception in isolated environment; do not patch the parser or fake a pass in Phase 1 | Runtime compatibility risk pending execution; Phase 2 repair, Phase 3 parser |
| CFG-002 | `Experiment.fromFile/toFile`, `ExperimentYAMLOutput.parseInput`; CFG-LOAD/WRITE | Fully validated atomic settings versus partial mutation, no enum/type checks, mandatory image bit-size and hand-quoted YAML | Omitted-time defaults, image without raw fields, bad types/enums, unsafe tags, zero dimensions/step, quoted paths and missing files; separate parse blocker from downstream validation results | Static configuration risks; Phases 3/4 |
| IO-001 | `please/constants.py`, `please/io/readers.py`, `LEEMFUNCTIONS.get_img_array/process_LEEM_Data`; LOAD-* | Consistent TIF/TIFF, JPG/JPEG, case and L/B contract versus divergent filters and M enum | Format-family/case matrix through package and GUI readers; align validated input contract without claiming formerly unsupported modes work | Static format discrepancy; Phase 3 |
| IO-002 | `read_raw_data`, `process_LEEM_Data`; LOAD-*-RAW | Reading the 2×3 fixture as 1×3 returns `[[256,4096,65535]]`, treating the first row as a header | Executed package node below demonstrates smaller-dimension ambiguity; legacy-path execution remains pending | Reproduced package format limitation, not arbitrary corruption detection; Phase 3 |
| PHY-009 | `LEEMFUNCTIONS.smooth`; TRANS-LENGTH | Explicit validation error versus `None` for too-small/boolean length or unknown window, empty result for a too-short curve, nonfinite output for NaN/inf | Six strict expected failures below; validate finite input and effective window length before convolution | Reproduced smoothing validation defect; Phase 3 |
| PHY-010 | `LEEMFUNCTIONS.getRectCorners/crop_images`; LEEM-REGION | Equal corners should be valid and bounds rejected; actual equal-corner result `None`, outside slices silently empty/clipped | Two degenerate-corner and four boundary strict expected failures below; normalize inclusive corners and validate bounds | Reproduced region validation defects; Phase 3 |
| IO-003 | `WorkerThread.output_to_Text`; OUT-TEXT | Reject empty/unequal curves before writing versus discarded extra intensities, `IndexError` after partial output, or header-only empty file | Three strict expected failures below; validate row lengths before opening output | Reproduced text validation defects; Phase 3 |
| NAV-001 | `Viewer.showLEEMImage/showLEEDImage`; NAV-FRAME | Last frame's image and title agree versus `range(shape[2]-1)` excluding last image | Two distinguishable frames, navigate to final index; capture image data/title for LEEM and LEED; include one-frame stack | Static final-frame display defect; Phase 4 |
| UI-001 | `Viewer.outputIV`; OUT-LEEM/LEED | Chosen directory preserved versus indexing dialog result `[0]` | Actual Qt directory result type, temporary output directory and canceled dialogs; verify no incorrect path or partial output | Static Qt API mismatch risk; Phases 2/4 |
| AUX-001 | `source/process_ascii.py:main`; AUX-ASCII | Clear valid/invalid conversion versus exact CRLF marker/trailing-space assumptions and unset index | Tiny ASCII fixture with explicit marker/endianness and malformed variants; decide supported format before advertising | Investigation pending; Phase 3 |
| AUX-002 | `LEEMFUNCTIONS.gen_dat_files`, `WorkerThread.gen_Dat_Files`; AUX-RAW-CONVERT | Correct decoded pixels versus interpreting tail of compressed image bytes as pixels | Audit active callers; compare encoded tiny TIFF/PNG/JPEG with decoded reference; do not certify utility from its name | Static incomplete conversion path; Phase 3 |

## Executed evidence through the numerical-helper checkpoint

Fixture commit `9003554547e94551c07c6c7f1aeb384b71726c0c` records package-reader
reproductions in `docs/modernization/fixtures.md`. Numerical commit
`e485a0508681892e287401836df8acd0bae411f5` records helper/worker reproductions in
`docs/modernization/numerical-checks.md`. Both use the Qt6 runtime source at
`cf5d1cc0f8699e2f4e4120d23ad0a1afb2506674`; these companion branches may land
separately from this ledger. The executed current environment is CPython 3.15.2,
NumPy 2.5.5, Pillow 13.0.0, PyQt6/Qt 6.12.1, PyYAML 6.0.4, Traits 7.3.0 and
pytest 9.2.0. This is not the historical dependency environment.

From the numerical branch root, the recorded execution used
`/tmp/please-current-verify-env/bin/python -m pytest` with selections
`tests/characterization tests/scientific please/io/tests please/model/tests -q -ra`.
It collected 96 cases: **77 passed, 19 strict xfailed, no skips**. The numerical
additions account for 39 passes and 17 expected failures; the fixture foundation
accounts for 38 passes and two expected failures. This is a dated checkpoint,
not a final count including later configuration or GUI tests.

| ID | Exact node beneath the selected test directory | Outcome |
| --- | --- | --- |
| PHY-001 | `tests/scientific/test_image_precision.py::test_package_image_reader_preserves_sixteen_bit_pixels` (`.png`, `.tiff`) | Both clip the hand-authored 2×3 uint16 fixture to `[[0,1,255],[255,255,255]]`; strict expected failures |
| IO-002 | `tests/characterization/test_package_readers.py::test_opaque_header_cannot_validate_smaller_declared_dimensions` | Passing characterization of the documented ambiguity; not a corruption-detection claim |
| PHY-003 | `tests/scientific/test_lines.py::test_reverse_axis_line_includes_every_pixel` (2 cases) | Strict expected failures for the two start-only reverse lines |
| PHY-009 | `tests/scientific/test_smoothing.py::test_smoothing_rejects_invalid_parameters` (6 cases) | Strict expected failures for invalid-input handling |
| PHY-010 | `tests/scientific/test_crops.py::test_single_pixel_rectangle_is_valid` (2 cases), `test_crop_rejects_out_of_frame_bounds` (4 cases) | Strict expected failures for equal corners and invalid bounds |
| IO-003 | `tests/characterization/test_text_output.py::test_worker_rejects_unequal_or_empty_curves` (3 cases) | Strict expected failures for length/empty validation |

Valid text output preserves fractional means and float64 values; no integer
truncation is attributed to its writer. All new expected failures were reproduced
unmarked before strict, observed-exception-specific markers were added. Full
desktop behavior and the remaining static suspicions still need their own
callable or GUI evidence.

Strict expected failures must each identify a reproduced defect and assert the
intended answer; unexpected passes require review. Import/startup failures are
runtime blockers, not numerical expected failures. Tests must not duplicate the
source expression as their correctness oracle. A new defect may be appended
without renumbering IDs, and a disproved suspicion must retain its disposition.

Performance and GUI session blockers are recorded separately in the baseline
report. Phase 2 owns the dated measurement follow-up; Phase 4 budgets cannot be
claimed from static inspection. Reconcile later configuration and GUI evidence
with this checkpoint before declaring Phase 1 complete.
