# Known defects and investigation ledger

Recorded 2026-12-02 for source revision
`7c385ca53a1b7b1caac6b6c53aeff1ebd75eb0f5`. Every entry below is **static
inspection or a hand calculation**, unless a later execution record explicitly
upgrades it. Proposed reproduction routes are not claimed test commands or
successful application runs. Runtime/test branches add exact commands, fixture
identities, actual outputs and strict expected-failure node IDs as they execute.
The [scientific contract](scientific-contract.md) defines the intended rules.

| ID | Source location and affected workflow | Intended versus source-predicted result | Reproduction/remediation route | Status; owner |
| --- | --- | --- | --- | --- |
| PHY-001 | `source/LEEMFUNCTIONS.py:read_img`; `please/io/readers.py:read_image_data`; LOAD-*-IMG | uint16 `[256,4096,65535]` retained versus conversion to 8-bit `L` | Generate 2×3 TIFF/PNG fixture with values above 255; invoke both actual readers and compare each pixel; preserve native unsigned grayscale precision | Static precision defect; Phase 3 |
| PHY-002 | `Viewer.extractLEEMWindows`, `processLEEDIV`, `averageLEEDIV`, `outputIV`; LEEM-REGION/LEED-EXTRACT/AVERAGE/OUT | Inclusive 3×3 ones mean 1 versus hand-predicted 9/4=2.25 | Invoke actual callable extraction with controlled plot/output sink; asymmetric rectangle verifies 6.5 mean, then correct denominator to included pixel count | Hand-predicted area defect; Phase 3 |
| PHY-003 | `source/bline.py:bline`; LEEM-LINE | Reverse horizontal `(3,1)`→`(0,1)` includes four points versus signed loop predicting only start; vertical analogous | Call helper for both directions, all octants and same-point; fix signed bounds without changing diagonal tie rule | Static line-direction defect; Phase 3 |
| PHY-004 | `Viewer.update_LEEM_img_after_load/update_LEED_img_after_load`; AXIS-ENERGY | Min 0, step .005 yields `[0,.005,.01,.015]` versus recursively rounded values; max/count not validated | Invoke axis-building callable at .005 step, compare independent arithmetic; add count mismatch fixture; replace cumulative rounding | Static axis defect; Phase 3 |
| PHY-005 | `Viewer.retrieve_LEEM_data`, `handleLEEMMouseMoved`; LEEM-HOVER | Repeated hover returns identical float64 smoothed values versus `dat3ds=data.copy()` retaining integer dtype and truncating cache assignment | Use uint16 ramp with fractional smoothing result, hover twice; inspect plotted values rather than cache internals; export fractional means separately to avoid assuming its writer truncates | Static hover cache precision risk; Phases 3/4 |
| PHY-006 | `Viewer.handleLEEMClick`, `outputIV`, `processLEEDIV`, `averageLEEDIV`, `load_LEED_experiment`, `update_LEED_img_after_load`; AXIS-TIME-* | Same time samples in all existing time plots/files versus energy arrays and stale LEED time flag | Time step .25 versus distinct energy axis; inspect each plot/file/title, then reload energy data; consistently select/reset axes | Static time-axis defect; Phases 3/4 |
| PHY-007 | `Viewer.handleLEEMMouseMoved`, `toggleReflectivity`; TRANS-NORMALIZE | Zeros normalize to finite zeros; toggles recompute display versus divide-by-zero and reused old smoothing cache | Actual hover path with zeros and `[2,4,1]`; toggle normalization after cache population; compare plotted values | Static normalization/cache risks; Phases 3/4 |
| PHY-008 | `Viewer.LEEDAutoBackgroundSelection2`, `processLEEDIV`, `outputIV`, `undoLEEDSelection`; LEED-BACKGROUND/UNDO/OUT | Each beam owns six bounded background windows versus missing edge checks, repeated plotting, export slice `[beam_idx:beam_idx+6]` | Two beams with 12 distinct background values, edge beam and undo; independently parse all files and match IDs; use grouped associations and validate all windows before commit | Static association/boundary defect; Phases 3/4 |
| CFG-001 | `source/experiment.py:Experiment.fromFile`; CFG-LOAD | Safe configuration load versus `yaml.load(f)` without explicit loader | Record installed PyYAML behavior with exact exception in isolated environment; do not patch the parser or fake a pass in Phase 1 | Runtime compatibility risk pending execution; Phase 2 repair, Phase 3 parser |
| CFG-002 | `Experiment.fromFile/toFile`, `ExperimentYAMLOutput.parseInput`; CFG-LOAD/WRITE | Fully validated atomic settings versus partial mutation, no enum/type checks, mandatory image bit-size and hand-quoted YAML | Omitted-time defaults, image without raw fields, bad types/enums, unsafe tags, zero dimensions/step, quoted paths and missing files; separate parse blocker from downstream validation results | Static configuration risks; Phases 3/4 |
| IO-001 | `please/constants.py`, `please/io/readers.py`, `LEEMFUNCTIONS.get_img_array/process_LEEM_Data`; LOAD-* | Consistent TIF/TIFF, JPG/JPEG, case and L/B contract versus divergent filters and M enum | Format-family/case matrix through package and GUI readers; align validated input contract without claiming formerly unsupported modes work | Static format discrepancy; Phase 3 |
| IO-002 | `read_raw_data`, `process_LEEM_Data`; LOAD-*-RAW | Exact payload when independent header metadata exists versus suffix inference masking some truncated/wrong-dimension input | Header/no-header, short payload and independently known total-length cases; explicitly demonstrate ambiguous opaque-header case | Known format limitation, not arbitrary corruption detection; Phase 3 |
| NAV-001 | `Viewer.showLEEMImage/showLEEDImage`; NAV-FRAME | Last frame's image and title agree versus `range(shape[2]-1)` excluding last image | Two distinguishable frames, navigate to final index; capture image data/title for LEEM and LEED; include one-frame stack | Static final-frame display defect; Phase 4 |
| UI-001 | `Viewer.outputIV`; OUT-LEEM/LEED | Chosen directory preserved versus indexing dialog result `[0]` | Actual Qt directory result type, temporary output directory and canceled dialogs; verify no incorrect path or partial output | Static Qt API mismatch risk; Phases 2/4 |
| AUX-001 | `source/process_ascii.py:main`; AUX-ASCII | Clear valid/invalid conversion versus exact CRLF marker/trailing-space assumptions and unset index | Tiny ASCII fixture with explicit marker/endianness and malformed variants; decide supported format before advertising | Investigation pending; Phase 3 |
| AUX-002 | `LEEMFUNCTIONS.gen_dat_files`, `WorkerThread.gen_Dat_Files`; AUX-RAW-CONVERT | Correct decoded pixels versus interpreting tail of compressed image bytes as pixels | Audit active callers; compare encoded tiny TIFF/PNG/JPEG with decoded reference; do not certify utility from its name | Static incomplete conversion path; Phase 3 |

Strict expected failures must each identify a reproduced defect and assert the
intended answer; unexpected passes require review. Import/startup failures are
runtime blockers, not numerical expected failures. Tests must not duplicate the
source expression as their correctness oracle. A new defect may be appended
without renumbering IDs, and a disproved suspicion must retain its disposition.

Performance and GUI session blockers are recorded separately in the baseline
report. Phase 2 owns the dated measurement follow-up; Phase 4 budgets cannot be
claimed from static inspection. The initial ledger has no completed execution
claims and must be reconciled with the executable evidence before Phase 1 is
declared complete.
