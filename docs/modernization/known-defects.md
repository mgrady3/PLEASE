# Known defects and investigation ledger

Recorded 2026-12-02 for source revision
`7c385ca53a1b7b1caac6b6c53aeff1ebd75eb0f5`. Entries distinguish **static
inspection/hand calculations** from the executed evidence summarized below.
Proposed reproduction routes are not claimed test commands or successful
application runs. Execution records identify their own current Qt6 runtime and
test revisions; the production scientific calculations remain unchanged.
The [scientific contract](scientific-contract.md) defines the intended rules.

| ID | Source location and affected workflow | Intended versus observed or source-predicted result | Reproduction/remediation route | Status; owner |
| --- | --- | --- | --- | --- |
| PHY-001 | `source/LEEMFUNCTIONS.py:read_img`; `please/io/readers.py:read_image_data`; LOAD-*-IMG | uint16 `[256,4096,65535]` retained versus package-reader output `[255,255,255]` | Executed package TIFF/PNG nodes below; legacy-reader reproduction also executed; preserve native unsigned grayscale precision | Reproduced package and legacy precision defect; Phase 3 |
| PHY-002 | `Viewer.extractLEEMWindows`, `processLEEDIV`, `averageLEEDIV`, `outputIV`; LEEM-REGION/LEED-EXTRACT/AVERAGE/OUT | Inclusive 3×3 ones mean 1 versus hand-predicted 9/4=2.25 | Invoke actual callable extraction with controlled plot/output sink; asymmetric rectangle verifies 6.5 mean, then correct denominator to included pixel count | Reproduced extraction, averaging and export area defect; Phase 3 |
| PHY-003 | `source/bline.py:bline`; LEEM-LINE | Reverse horizontal `(3,1)`→`(0,1)` must include four points; actual `[(3,1)]`; vertical `(1,3)`→`(1,0)` actual `[(1,3)]` | Executed reverse-line nodes below; valid directions, all octants and same-point checks pass; fix signed bounds without changing diagonal tie rule | Reproduced line-direction defect; Phase 3 |
| PHY-004 | `Viewer.update_LEEM_img_after_load/update_LEED_img_after_load`; AXIS-ENERGY | Min 0, step .005 yields `[0,.005,.01,.015]` versus recursively rounded values; max/count not validated | Invoke axis-building callable at .005 step, compare independent arithmetic; add count mismatch fixture; replace cumulative rounding | Reproduced rounding and count-validation defect; Phase 3 |
| PHY-005 | `Viewer.retrieve_LEEM_data`, `handleLEEMMouseMoved`; LEEM-HOVER | Repeated hover returns identical float64 smoothed values versus `dat3ds=data.copy()` retaining integer dtype and truncating cache assignment | Use uint16 ramp with fractional smoothing result, hover twice; inspect plotted values rather than cache internals; export fractional means separately to avoid assuming its writer truncates | Reproduced hover cache precision defect; Phases 3/4 |
| PHY-006 | `Viewer.handleLEEMClick`, `outputIV`, `processLEEDIV`, `averageLEEDIV`, `load_LEED_experiment`, `update_LEED_img_after_load`; AXIS-TIME-* | Same time samples in all existing time plots/files versus energy arrays and stale LEED time flag | Time step .25 versus distinct energy axis; inspect each plot/file/title, then reload energy data; consistently select/reset axes | Reproduced plot, initial title and export defects; reload flag remains static; Phases 3/4 |
| PHY-007 | `Viewer.handleLEEMMouseMoved`, `toggleReflectivity`; TRANS-NORMALIZE | Zeros normalize to finite zeros; toggles recompute display versus divide-by-zero and reused old smoothing cache | Actual hover path with zeros and `[2,4,1]`; toggle normalization after cache population; compare plotted values | Reproduced zero normalization and toggle-cache defects; Phases 3/4 |
| PHY-008 | `Viewer.LEEDAutoBackgroundSelection2`, `processLEEDIV`, `outputIV`, `undoLEEDSelection`; LEED-BACKGROUND/UNDO/OUT | Each beam owns six bounded background windows versus missing edge checks, repeated plotting, export slice `[beam_idx:beam_idx+6]` | Two beams with 12 distinct background values, edge beam and undo; independently parse all files and match IDs; use grouped associations and validate all windows before commit | Reproduced export association and background bounds defects; repeated plotting/lifecycle remain static; Phases 3/4 |
| CFG-001 | `source/experiment.py:Experiment.fromFile`; CFG-LOAD | Safe configuration load; current parser rejects unsafe tuple tags with `ConstructorError` | Executed safe-parser node below; historical missing-loader blocker was repaired separately in the Qt6 runtime | Safe-loader runtime repair verified; no numerical xfail; Phase 2 repair, Phase 3 parser |
| CFG-002 | `Experiment.fromFile/toFile`, `ExperimentYAMLOutput.parseInput`; CFG-LOAD/WRITE | Fully validated atomic settings versus partial mutation, no enum/type checks, mandatory image bit-size and hand-quoted YAML | Omitted-time defaults, image without raw fields, bad types/enums, unsafe tags, zero dimensions/step, quoted paths and missing files; separate parse blocker from downstream validation results | Reproduced validation, partial mutation, image/time metadata and quoting defects; Phases 3/4 |
| IO-001 | `please/constants.py`, `please/io/readers.py`, `LEEMFUNCTIONS.get_img_array/process_LEEM_Data`; LOAD-* | Consistent TIF/TIFF, JPG/JPEG, case and L/B contract versus divergent filters and M enum | Format-family/case matrix through package and GUI readers; align validated input contract without claiming formerly unsupported modes work | Reproduced raw/image case and hidden-image defects; remaining enum/alias discrepancies static; Phase 3 |
| IO-002 | `read_raw_data`, `process_LEEM_Data`; LOAD-*-RAW | Reading the 2×3 fixture as 1×3 returns `[[256,4096,65535]]`, treating the first row as a header | Executed package node below demonstrates smaller-dimension ambiguity; legacy-path execution also confirms this ambiguity | Reproduced package and legacy format limitation, not arbitrary corruption detection; Phase 3 |
| PHY-009 | `LEEMFUNCTIONS.smooth`; TRANS-LENGTH | Explicit validation error versus `None` for too-small/boolean length or unknown window, empty result for a too-short curve, nonfinite output for NaN/inf | Six strict expected failures below; validate finite input and effective window length before convolution | Reproduced smoothing validation defect; Phase 3 |
| PHY-010 | `LEEMFUNCTIONS.getRectCorners/crop_images`; LEEM-REGION | Equal corners should be valid and bounds rejected; actual equal-corner result `None`, outside slices silently empty/clipped | Two degenerate-corner and four boundary strict expected failures below; normalize inclusive corners and validate bounds | Reproduced region validation defects; Phase 3 |
| IO-003 | `WorkerThread.output_to_Text`; OUT-TEXT | Reject empty/unequal curves before writing versus discarded extra intensities, `IndexError` after partial output, or header-only empty file | Three strict expected failures below; validate row lengths before opening output | Reproduced text validation defects; Phase 3 |
| IO-004 | `LEEMFUNCTIONS.read_img`; LOAD-*-IMG | Declared 8/16-bit zero images should retain encoded unsigned dtype; legacy output is uint64 from maximum-based dtype guessing | Executed zero-image contract node below; derive depth from source encoding | Reproduced image dtype defect; Phase 3 |
| NAV-001 | `Viewer.showLEEMImage/showLEEDImage`; NAV-FRAME | Last frame's image and title agree versus `range(shape[2]-1)` excluding last image | Two distinguishable frames, navigate to final index; capture image data/title for LEEM and LEED; include one-frame stack | Reproduced final-frame display defect; Phase 4 |
| UI-001 | `Viewer.outputIV`; OUT-LEEM/LEED | Chosen directory preserved versus indexing dialog result `[0]` | Actual Qt directory result type, temporary output directory and canceled dialogs; verify no incorrect path or partial output | Current supplied-directory exports pass; native cancellation/error behavior unverified; Phases 2/4 |
| AUX-001 | `source/process_ascii.py:main`; AUX-ASCII | Clear valid/invalid conversion versus exact CRLF marker/trailing-space assumptions and unset index | Tiny ASCII fixture with explicit marker/endianness and malformed variants; decide supported format before advertising | Investigation pending; Phase 3 |
| AUX-002 | `LEEMFUNCTIONS.gen_dat_files`, `WorkerThread.gen_Dat_Files`; AUX-RAW-CONVERT | Correct decoded pixels versus interpreting tail of compressed image bytes as pixels | Audit active callers; compare encoded tiny TIFF/PNG/JPEG with decoded reference; do not certify utility from its name | Static incomplete conversion path; Phase 3 |

## Reconciled executed evidence (2026-12-02)

The following records were read at the exact commits listed here. Their source
runtime is `c279b9c5fac0c758562bbabdf53f6be742160f94`, with scientific
calculations unchanged from `7c385ca53a1b7b1caac6b6c53aeff1ebd75eb0f5`.
The owner required current dependencies and prohibited PyQt5; no historical
PyQt5 environment or scientific algorithm repair is claimed by this evidence.
CPython 3.15.2, NumPy 2.5.5, Pillow 13.0.0, PyQt6/Qt 6.12.1,
PyYAML 6.0.4, Traits 7.3.0 and pytest 9.2.0 were recorded.

From each evidence checkout root after its documented current-runtime setup,
the helper/reader selection is `python -m pytest tests/characterization
 tests/scientific please/io/tests please/model/tests -q -ra` (one shell line).
GUI checks use `python -m pytest tests/gui -q -ra`; their fixtures select Qt
`offscreen`. Actual interpreter paths and precise checkpoint counts remain in
the linked records. These separate branch counts overlap and must not be added
as though they were an integrated test run. The later runtime commit `7be4b5a425592f2e76905bdd45faf35fa4b6ad7d`
adds the Ubuntu EGL prerequisite without changing application source. Final
combined integration and independent reviews are recorded in the
[acceptance mapping](phase-1-acceptance.md); owner final review remains pending.

Each table gives exact node names with parameter cases as recorded by its
owning evidence document. Strict expected failures assert intended answers,
were first reproduced unmarked, and accept only the observed failure type.
Unexpected passes require review; import/setup failures are never scientific
expected failures. IDs in these tables supersede static predictions above.
`IO-004` is the newly reproduced all-zero image dtype defect (Phase 3).

### reader-config-checks

Evidence: [reader-config-checks.md](reader-config-checks.md), commit `c9b8e154db33bb7a0cc00dd11ca0781b3e5b2557`.

Nodes below are under `tests/scientific/`; reader/config corrections belong to Phase 3, recoverable GUI handling to Phase 4.

| ID | Exact test node | Intended and observed outcome |
| --- | --- | --- |
| PHY-001 | `test_legacy_image_contract.py::test_legacy_image_reader_preserves_sixteen_bit_pixels` (`.png`, `.tif`, `.tiff`) | Preserve `[256,4096,65535]`; actual lower row `[255,255,255]`, assertion failure. |
| IO-004 | `test_legacy_image_contract.py::test_legacy_zero_image_keeps_unsigned_eight_bit_dtype` | Declared 8-bit zero image stays uint8; maximum-based guessing produces uint64, assertion failure. |
| IO-001 | `test_legacy_image_contract.py::test_legacy_raw_stack_accepts_uppercase_dat_suffix` | `.DAT` is an accepted case variant; current lowercase filter leaves an empty list and raises `IndexError`. |
| IO-001 | `test_legacy_image_contract.py::test_legacy_image_stack_accepts_case_variant_suffix` | `.PNG` loads when PNG is requested; actual result `None`, assertion failure. |
| IO-001 | `test_legacy_image_contract.py::test_legacy_image_stack_excludes_hidden_frames` | One visible frame `[[[10]]]`; actual stack `[[[50,10]]]` includes hidden `.hidden.png`, assertion failure. |
| CFG-002 | `test_config_contract.py::test_configuration_rejects_invalid_settings` (16 parameter cases) | Reject invalid boolean/type/enum/depth/order/dimensions/step/nonfinite settings before use; every case loads without a validation error. `pytest.raises` fails. Energy validation cases are energy scans; time-step cases are time scans. |
| CFG-002 | `test_config_contract.py::test_image_configuration_loads_without_raw_only_settings` | Image without raw bit/order fields loads `(3,4)` dimensions; missing `Bit Size` leaves `('', '')`, assertion failure. |
| CFG-002 | `test_config_contract.py::test_invalid_reload_does_not_partially_replace_settings` | Invalid reload preserves prior name `synthetic`; actual name becomes `replacement` before missing-key handling, assertion failure. |
| CFG-002 | `test_config_contract.py::test_time_configuration_does_not_require_an_energy_range` | Time-only metadata retains `(True,0.25)`; missing energy section leaves defaults `(False,1.0)`, assertion failure. |
| CFG-002 | `test_config_contract.py::test_configuration_writer_escapes_quoted_paths` | Quoted directory name round-trips; handwritten quoting produces invalid YAML and `ParserError`. |

### numerical-checks

Evidence: [numerical-checks.md](numerical-checks.md), commit `b340d256134814b46075aeab4ce3fbef501975ba`.

Line, crop and smoothing nodes are under `tests/scientific/`; text output is under `tests/characterization/`.

| Defect | Executed node(s) | Intended versus observed | Owner |
| --- | --- | --- | --- |
| PHY-003 | `test_lines.py::test_reverse_axis_line_includes_every_pixel` (2 cases) | Four ordered pixels versus only the start | Phase 3 |
| PHY-009 | `test_smoothing.py::test_smoothing_rejects_invalid_parameters` (6 cases) | Explicit validation error versus `None` for too-small/boolean length or unknown window, an empty array for a two-sample curve at length four, and nonfinite arrays for NaN/inf input | Phase 3 |
| PHY-010 | `test_crops.py::test_single_pixel_rectangle_is_valid` (2 cases) | Matching inclusive corners versus `None` | Phase 3 |
| PHY-010 | `test_crops.py::test_crop_rejects_out_of_frame_bounds` (4 cases) | Reject each invalid row/column boundary versus silently empty or clipped slices | Phase 3 |
| IO-003 | `test_text_output.py::test_worker_rejects_unequal_or_empty_curves` (3 cases) | Reject unequal/zero lengths versus discard extra intensities, raise `IndexError` after partially writing missing intensities, or write a header-only empty curve | Phase 3 |

### gui-characterization

Evidence: [gui-characterization.md](gui-characterization.md), commit `501c1adfbbffa35cef0bddf6c74e7229e97817b9`.

Nodes below are under `tests/gui/`.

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

### export-characterization

Evidence: [export-characterization.md](export-characterization.md), commit `0dfe997228a8afac5cc81c81bbc72d6caeebdf64`.

Nodes below are under `tests/gui/test_exports.py`.

| ID | Node under `tests/gui/test_exports.py` | Intended versus actual result | Owner |
| --- | --- | --- | --- |
| PHY-002 | `test_leed_export_uses_inclusive_fractional_mean` | A nine-pixel window with per-frame sums `[1,2,3,4]` yields `[1/9,2/9,3/9,4/9]`; actual file has `[.25,.5,.75,1]` | Phase 3 |
| PHY-002 | `test_leed_average_export_keeps_equal_beam_weight` | Equal-weight window means 1 and 3 average to 2 in `curve.txt`; actual file has 3.46875 | Phase 3 |
| PHY-006 | `test_time_export_uses_seconds_axis` (LEEM/LEED) | `[0,.25,.5,.75]`; actual `[-.1,0,.1,.2]` | Phases 3/4 |
| PHY-006 | `test_time_export_labels_time_header` (LEEM/LEED) | `t\tI`; actual `E\tI` | Phases 3/4 |
| PHY-008 | `test_export_associates_each_background_with_its_beam[k-beam]` (k=0..5, beam=0..1) | All six first-beam associations pass. Second beam expects impulse frames 6..11; actual frames 1..6 belong to the wrong background group. | Phases 3/4 |
| PHY-008 | `test_automatic_background_rejects_out_of_frame_windows` | Reject an unbounded background layout for beam center `(5,5)`, radius 5, in a 40×40 frame; actual stores six windows including negative coordinates | Phase 4 |

### Additional passing evidence and unresolved claims

- PHY-001: `tests/scientific/test_image_precision.py::test_package_image_reader_preserves_sixteen_bit_pixels`
  (`.png`, `.tiff`) also strictly xfails: expected original 2×3 uint16 values,
  observed `[[0,1,255],[255,255,255]]`.
- IO-002: `tests/characterization/test_package_readers.py::test_opaque_header_cannot_validate_smaller_declared_dimensions`
  and `tests/characterization/test_legacy_readers.py::test_legacy_raw_header_inference_cannot_validate_smaller_dimensions`
  pass as characterizations: both return `[[256,4096,65535]]` when a 2×3
  payload is declared 1×3. Phase 3 must retain the opaque-header limitation.
- CFG-001: `tests/characterization/test_experiment_config.py::test_config_rejects_unsafe_yaml_tags`
  verifies unsafe tuple-tag rejection
  with `ConstructorError` using the actual safe parser. The former loader API
  blocker is repaired by Phase 2; CFG-002 validation defects remain open.
- UI-001: real `Viewer.outputIV` and workers write the chosen temporary directory
  in export tests; only dialog choices are supplied. Do not keep claiming that
  this current path is blocked by the historical `[0]` API mismatch. Native
  dialogs, cancellation, failed writes and partial-success handling remain
  Phase 4 acceptance work.
- PHY-006 stale LEED time flag on reload, PHY-008 repeated plotting and full
  undo/cache lifecycle, one-frame navigation, package M/B enum consistency,
  mixed aliases, AUX-001 ASCII conversion and AUX-002 raw conversion remain
  static or untested claims. Their owners and remediation routes in the ledger
  remain applicable; no expected-failure marker is justified solely by them.

The four-frame real-data [baseline](baseline.md), read at
`49cbd546aac577f9fc8d85f6b9fb1157c602b9b8`, independently reproduces PHY-002:
LEED first-beam sum 123 should yield `123/9=13.666666666666666`, but plot and
export both give `30.75`. Export agreement is not scientific correctness.
It records startup, loading, extraction, export, shutdown, inspected screenshots
and bounded timings. Full 300/260-frame measurements are a dated Phase 2
follow-up before Phase 4 sets budgets. Manual desktop and other-platform
acceptance remain open. See [Phase 1 acceptance mapping](phase-1-acceptance.md).

## Final coverage-gap reconciliation (2026-12-02)

The all-zero and independent background additions extend the earlier checkpoints;
the old branch counts above are historical, not the final integration total.
See [acceptance mapping](phase-1-acceptance.md) for the final source revisions,
combined command/results and independent review boundary.

| ID / requirement | Exact added nodes | Independent expectation and disposition |
| --- | --- | --- |
| PHY-001 / IO-004: encoded uint16 zeros | `tests/scientific/test_zero_image_precision.py::test_zero_image_preserves_values[png16-package,png16-legacy,tiff16-package,tiff16-legacy]` and `test_zero_image_preserves_declared_dtype` with the same four cases | Literal 2×3 uint16 zero PNG/TIFF fixtures: four exact value/shape checks pass; four strict dtype xfails expect uint16 but observe package uint8 / legacy uint64. See [zero-image checks](zero-image-checks.md). Phase 3 corrections remain open. |
| PHY-002: every background export intensity | `tests/gui/test_exports.py::test_background_export_every_intensity[position-window]`: positions left/right, windows beam/0..5 (14 cases) | Independent `(160,200,14)` stack, literal centers, one impulse per background and beam. Every parsed axis/intensity row is checked; intended beam values 13/121 and 14/121, background j value (j+1)/9. Actual denominator is 100 for beams and 4 for backgrounds. Fourteen strict xfails; Phase 3. |
| PHY-008: all background associations | `tests/gui/test_exports.py::test_export_associates_each_background_with_its_beam[k-beam]` (12 cases) | All fourteen rows compared with literal unit impulses after factoring amplitude out to isolate association. Six first-beam cases pass; six second-beam cases strictly xfail. Expected frame 6+k, actual 1+k. Phases 3/4. |

The fourteen-frame export fixture replaces the earlier twelve-background-only
fixture. [Export evidence](export-characterization.md) records literal geometry,
headers, filename/axis checks and independent full-value expectations. These
coverage closures do not repair PHY-001, IO-004, PHY-002 or PHY-008, and do not
convert deferred native desktop/lifecycle investigations into passes.
