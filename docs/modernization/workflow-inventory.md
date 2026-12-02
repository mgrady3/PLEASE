# Supported workflow inventory

Inspected 2026-12-02 at `7c385ca53a1b7b1caac6b6c53aeff1ebd75eb0f5`.
This inventory records **static source inspection**, not a successful desktop
session. Runtime evidence belongs in `docs/modernization/baseline.md`; regression
results belong with their tests. A workflow marked supported is a preservation
requirement, not a claim that its historical implementation is correct.

Symbols without a module prefix below are methods of `Viewer` in
[source/please.py](../../source/please.py); menu connections are in
`MainWindow.setupMenu`. Companion deliverables `scientific-contract.md` and
`known-defects.md` will define intended rules and distinguish suspected defects
from reproduced ones. Phase 3 owns calculations and validation; Phase 4
owns desktop integration. Phase 2 first provides a runnable desktop environment.
The owner subsequently authorized a separate current-dependency/PyQt6 runtime
prerequisite. Its executed results must identify the migrated revision rather
than being attributed to this original-source inspection.

## Configuration and input

| ID | Entry and implementation | Input → expected output | Current evidence | Disposition; verification route; owner |
| --- | --- | --- | --- | --- |
| CFG-LOAD | Load Experiment button; `load_experiment`, `source/experiment.py:Experiment.fromFile` | YAML → validated LEEM/LEED settings and selected tab | Parser uses loaderless `yaml.load`, mutates attributes progressively, catches only missing keys; CFG-001/002 | Supported; legacy/default/invalid YAML cases plus GUI load/cancel; Phases 2/3/4 |
| CFG-WRITE | File → Generate Experiment Config File; `createExperimentConfigFile`, `source/yamloutput.py:ExperimentYAMLOutput.parseInput`, `Experiment.toFile` | GUI fields → reloadable YAML at chosen data path | Writer emits energy, time, raw and image fields; manually quotes strings; time UI disables energy inputs | Supported; round-trip paths with spaces/quotes, energy and time, raw and image; Phases 3/4 |
| LOAD-LEEM-RAW | Load LEEM Raw YAML; `load_LEEM_experiment`, `source/qthreads.py:WorkerThread.load_LEEM`, `source/LEEMFUNCTIONS.py:process_LEEM_Data` | Raw frames + dimensions/bits/order → `(height,width,frame)` stack | Case-sensitive `.dat`, hidden files excluded, lexical sort, inferred leading header | Supported; both byte orders, headers, non-square values and file identities; Phase 3 |
| LOAD-LEED-RAW | Load LEED Raw YAML; `load_LEED_experiment`, `WorkerThread.load_LEED` | Raw frames → LEED stack | Same scientific reader as LEEM; separate worker error path | Supported; same reader cases and separate LEED load smoke; Phases 3/4 |
| LOAD-LEEM-IMG | Load LEEM Image YAML; `load_LEEM_experiment`, `WorkerThread.load_LEEM_Images`, `LEEMFUNCTIONS.get_img_array/read_img` | TIFF/PNG/JPEG stack → grayscale stack preserving supported precision | Exact suffix filter, `.tif`/`.tiff` fallback, lexical sort; `convert('L')` loses high depth | Supported; aliases, color rule, 16-bit values, shape mismatch; Phase 3 |
| LOAD-LEED-IMG | Load LEED Image YAML; `load_LEED_experiment`, `WorkerThread.load_LEED_Images` | Image stack → LEED display data | Same loader; worker docstring and GUI errors advertise JPEG | Supported; shared reader checks plus LEED route; Phases 3/4 |
| LOAD-EMPTY | Load YAML pointing to empty/missing folder; same workers/readers | Empty/missing input → recoverable error without replacing previous data | Raw loader indexes `files[0]`; image loader returns `None`; some exceptions only print | Supported failure handling; empty, missing and unsupported input fixtures; Phases 3/4 |
| LOAD-MISMATCH | Load stack with unlike dimensions, count or settings; same loaders and `update_*_img_after_load` | Inconsistent metadata/frames → explicit failure | Image `dstack` can reject shape mismatch; raw suffix payload can mask wrong dimensions; `Max` not used to build axes | Supported failure handling; asymmetric frame, count and settings cases; Phases 3/4 |
| LOAD-PACKAGE | Python API; `please/io/readers.py:read_raw_data/read_image_data` | One supported file → 2-D array | Partial package refactor coexists with GUI; only PNG/TIFF image suffixes, raw accepts DAT case-insensitively | Retain useful regressions until migration explicitly retires duplicate; value checks against independent fixture; Phase 3 |

## Extraction and desktop state

| ID | Entry and implementation | Input → expected output | Current evidence | Disposition; verification route; owner |
| --- | --- | --- | --- | --- |
| LEEM-HOVER | Move mouse over LEEM image; `handleLEEMMouseMoved` | Pixel + stack → live point curve and crosshair | Maps flipped display to array, uses energy/time axis, optional normalize then smooth; cache defects PHY-005/007 | Supported; asymmetric corner/center fixture, outside coordinates, transform toggles; Phases 3/4 |
| LEEM-POINT | Click LEEM image; `handleLEEMClick` | Pixel → pinned curve in separate window, selection marker | Uses last hover coordinate and always energy axis; no reflectivity rescale | Supported; compare clicked/hover pixel and retained values; time correction PHY-006; Phases 3/4 |
| LEEM-REGION | LEEM menu enable rectangular selection, two clicks, extract; `handleLEEMWindow`, `extractLEEMWindows` | Inclusive corners → mean per frame | Corners reordered, equal coordinate rejected by `getRectCorners`; inclusive slices divided by endpoint differences | Supported; reversed corners, single pixel, full frame, boundary cases, hand means; Phases 3/4 |
| LEEM-LINE | LEEM menu enable line selection, two clicks, extract; `handleLEEMLineProfile`, `extractLEEMLineProfiles`, `source/bline.py:bline` | Directed endpoints + current frame → intensity versus sample index | Uses current frame at extraction, optional smoothing; reverse horizontal/vertical defect PHY-003 | Supported; all octants, reversed and same-point lines, frame change; Phases 3/4 |
| LEEM-CLEAR | LEEM clear point/rectangle/line menu actions; `clearLEEMIV`, `clearLEEMWindows`, `clearLEEMLines` | Existing selections → empty appropriate graphics/data | Separate clear methods reset overlapping click/marker state; no individual LEEM undo action connected | Supported clear operations; select/clear/reselect each mode; Phase 4 |
| NAV-FRAME | Left/right arrow on active image tab; `keyPressEvent`, `showLEEMImage`, `showLEEDImage` | Frame index → corresponding image and axis title | Navigation bounds include final frame; image setters exclude it (NAV-001) | Supported for LEEM/LEED; first/last/single-frame fixtures and image-title agreement; Phase 4 |
| LEED-WINDOW | Click LEED image; CONFIG window size; `apply_LEED_window_size`, `handleLEEDClick` | Center + stored radius → selected beam window | Each selection stores radius; click near edge rejected; drawing span `2r`, inclusive payload `2r+1` | Supported; multiple sizes, all edges, actual selected pixels; Phases 3/4 |
| LEED-EXTRACT | LEED → Extract I(V); `processLEEDIV` | Selected beam windows → individual mean curves | Inclusive region divided by `(2r)^2`; background plots nested inside beam loop | Supported; constant/asymmetric windows and number of plotted curves; Phases 3/4 |
| LEED-AVERAGE | LEED → Average I(V); `averageLEEDIV`; CONFIG average-output checkbox | At least two beams → equal-weight mean of beam means | Averages extracted curves, retains unsmoothed average, applies smoothing for plot/export | Supported; unequal window areas and distinguishable curves; Phases 3/4 |
| LEED-BACKGROUND | LEED → Auto Background Selection; `LEEDAutoBackgroundSelection2` | Each beam → six smaller surrounding windows | Active method places centers every 60 degrees with 10-pixel buffer; no edge rejection; PHY-008 | Supported six-window workflow; two beams, known background identities, edges and display mapping; Phases 3/4 |
| LEED-UNDO | LEED → Undo Last Selection; `undoLEEDSelection` | Last beam → remaining beams and replot | Removes beam/center then calls extraction; existing background associations not updated | Supported; undo after background generation and averaging, then export; Phase 4 |
| LEED-CLEAR | LEED → Clear I(V); `clearLEEDIV` | All beams/backgrounds/average → empty state | Explicitly clears beam/background arrays and saved average | Supported; clear/reselect/reload with no stale export; Phase 4 |

## Transforms, axes and output

| ID | Entry and implementation | Input → expected output | Current evidence | Disposition; verification route; owner |
| --- | --- | --- | --- | --- |
| TRANS-FLAT | CONFIG → Flat, Apply; `validate_smoothing_settings`, `LEEMFUNCTIONS.smooth` | Curve + length → normalized boxcar convolution | Reflection extension, even-window alignment, plot and output flags | Supported; hand ramp/impulse/constant checks; Phase 3 |
| TRANS-HANNING | CONFIG → Hanning; same symbols | Curve + length → Hann-window convolution | Uses `numpy.hanning`; legacy spelling retained in UI/config | Supported; independent weight/edge checks; Phase 3 |
| TRANS-HAMMING | CONFIG → Hamming; same symbols | Curve + length → Hamming-window convolution | Uses normalized `numpy.hamming` | Supported; independent weight/edge checks; Phase 3 |
| TRANS-BARTLETT | CONFIG → Bartlett; same symbols | Curve + length → triangular-window convolution | Uses normalized `numpy.bartlett` | Supported; independent weight/edge checks; Phase 3 |
| TRANS-BLACKMAN | CONFIG → Blackman; same symbols | Curve + length → Blackman-window convolution | Uses normalized `numpy.blackman` | Supported; independent weight/edge checks; Phase 3 |
| TRANS-LENGTH | CONFIG smoothing length/enable; `validate_smoothing_settings`, `smoothing_statechange`, `smooth` | Integer length → effective even length; enable affects plot/export | Odd increments by one; helper rejects effective length ≤3, GUI only checks positive; input shorter than window not validated | Supported with validation; odd/even/too-short/invalid cases and cache settings changes; Phases 3/4 |
| TRANS-NORMALIZE | LEEM → reflectivity toggle; `toggleReflectivity`, `handleLEEMMouseMoved` | Raw positive curve → divide by its maximum, then optional smooth | Implemented only for hover; zero denominator and stale/integer cache risks; LEED action is `pass` | Preserve LEEM hover-only display transform; zero/nonfinite and toggle checks; no new LEED normalization; Phases 3/4 |
| AXIS-ENERGY | Load energy YAML, navigate/extract/export; `update_*_img_after_load` | Ordered frames + min/step → matching energy samples | Repeated addition rounded to two decimals, frame count drives length; max ignored | Supported with count validation; check four frames at min 0/step .005 against `[0,.005,.01,.015]` in plots/files and reject a metadata/frame count mismatch; PHY-004; Phase 3 |
| AXIS-TIME-LEEM | Time Series YAML; `retrieve_LEEM_data`, hover/region/navigation handlers | Time step → seconds from zero in supported actions | Hover, rectangles, image title/navigation use time; pinned and output use energy | Supported existing time workflow; check .25-second four-frame values `[0,.25,.5,.75]` and seconds labels in image titles, hover, pinned/region curves and existing exports, then reload energy data and check eV labels/values; PHY-006; Phases 3/4 |
| AXIS-TIME-LEED | Time Series YAML; `retrieve_LEED_data`, LEED handlers | Time step → seconds from zero | Label/navigation can use time, initial title/extraction/averaging/output use energy; non-time reload does not clear flag | Incomplete existing workflow to correct; check .25-second four-frame values `[0,.25,.5,.75]` and seconds labels in initial/navigated images, beam/background/average curves and files, then reload energy data and check eV labels/values; PHY-006; Phases 3/4 |
| OUT-LEEM | Output LEEM IV button/menu; `outputIV`, `WorkerThread.output_to_Text` | Pinned points → numbered tab-delimited files | Raw or once-smoothed intensities, energy axis, no normalization; rectangles/lines have no corresponding writer | Supported pinned export; independently parse all rows and filenames, time and fractional values; Phases 3/4 |
| OUT-LEED | Output LEED IV button/menu; same symbols | Beams or saved average → separate text files | Average is optional; otherwise numbered beams; background branch names `beam_` and `bkgd_` | Supported; compare plotted/exported smoothing, average freshness and path dialog; Phases 3/4 |
| OUT-BACKGROUND | Output LEED IV with backgrounds; `outputIV` | Each beam + its six backgrounds → seven associated files | Slices flat background list starting at beam index instead of `6*beam_index`; PHY-008 | Supported separate exports, external subtraction only; two-beam fixture; Phases 3/4 |
| OUT-TEXT | Worker `OUTPUT_TO_TEXT`; `WorkerThread.output_to_Text` | Axis/intensity pairs → `E\tI` header and one row per axis value | Uses `str`, no explicit precision or length checks; short intensity can leave partial file, extra intensities ignored | Supported; exact header/count, fractional round-trip, mismatch, time header decision; Phase 3 |

## Peripheral scope and documentation reconciliation

| ID | Entry and implementation | Input → expected output | Current evidence | Disposition; verification route; owner |
| --- | --- | --- | --- | --- |
| AUX-PEEM | YAML `Type: PEEM`; `load_PEEM_experiment` | PEEM images → LEEM tab with renamed title | Shim calls LEEM loader; README says partial support; package enum excludes PEEM | Incomplete; preserve existing shim during refactor, no spectroscopic feature promise; characterize image/time paths before release claims; Phases 3/4 |
| AUX-ASCII | `python source/process_ascii.py inputdirectory outputdirectory`; `main` | Instrument `.asc` files → uint16 `.dat` | Exact `Datasection\r\n` marker, assumes trailing space, native byte order; missing marker leaves index unset | Investigation pending; tiny valid/malformed ASCII fixture and explicit endian metadata before supported status; Phase 3 |
| AUX-RAW-CONVERT | Python helper `LEEMFUNCTIONS.gen_dat_files`, worker `gen_Dat_Files` | Encoded image/raw input → raw file | Strips inferred byte tail instead of decoding compressed images; no active GUI menu connection found | Incomplete; preserve source pending callers/provenance audit; never advertise generic image conversion; Phase 3 |
| AUX-OLD-BACKGROUND | Python method `LEEDAutoBackgroundSelection` | Beam → alternative six boxes | Superseded by menu-connected `LEEDAutoBackgroundSelection2` | Obsolete inactive alternative; no second supported workflow; remove only after call-site audit in Phase 3 |
| AUX-SUBTRACT | README transformation claim; no active subtraction method | Beam/background curves → externally processed difference | USAGE explicitly says subtraction occurs after export; Gaussian subtraction described as future work | Obsolete claim, not a feature commitment; Phase 5 corrects README, Phase 3 preserves separate curves |
| AUX-ENVIRONMENT | Help → Generate User Config File; `generateConfigInfo`, worker `outputConfigInfo` | Runtime environment → diagnostic files | Legacy environment reporting calls external commands | Supported diagnostic intent; inspect paths/process failure after startup repair; Phases 2/4 |
| APP-EXIT | Exit menu/button/window; `MainWindow.quit`, launcher | Running session → stopped process | Static entry points only; outstanding worker behavior not established | Supported lifecycle; load/export then close and observe worker shutdown; Phases 2/4 |

README and USAGE remain historical usage evidence. Their advice to edit committed
sample YAML is replaced for regression work by temporary configuration copies.
The package's format/byte-order enums are not proof of the GUI's format contract.
USAGE says `bkgnd`; the writer actually spells filenames `bkgd_`. Preserve the
writer spelling for downstream compatibility and document it in Phase 5.
Neither rectangle/line file export nor LEED normalization is implemented, so this
inventory does not introduce those features. GUI acceptance for all supported rows
remains pending until the relevant runtime and desktop gates execute.
