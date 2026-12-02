# Scientific contract and compatibility decisions

Recorded 2026-12-02 against `7c385ca53a1b7b1caac6b6c53aeff1ebd75eb0f5`.
This document separates static observations from intended rules for Phase 3.
It changes no production calculations. The [workflow inventory](workflow-inventory.md)
defines scope; the [defect ledger](known-defects.md) records evidence status.
The separately authorized PyQt6/current-dependency prerequisite changes the
execution environment, not these numerical expectations; subsequent evidence
must name its own runtime revision and installed versions.

## Compatibility decision

The owner approved **corrected scientific defaults** on 2026-12-02: “Yes—fix bugs
and explain changed results.” Each later correction needs a focused review,
independently calculated fixture, reproduced before/after output and release notes.
No historical compatibility mode is authorized or needed without a concrete use
case and bounded tests. This policy does not treat every output difference as a
bug, expand feature scope, or approve the specific implementation of a correction.

The intended rules below settle the initial implementation contract. Domain choices
that remain unverified are called out with an owner and impact; an unexecuted GUI
check is not scientific acceptance.

## SC-ARRAY: arrays and pixel coordinates

**Observed:** raw and image loaders stack `(height,width,frame)`. The GUI displays
`D[::-1,:,k].T`; hover maps display coordinates through `int`, then inverts the row.
Click/rectangle/line boundaries differ and some rely on stale hover state.

**Intended:** keep immutable raw values in `D[row,column,frame]`; row zero is the
first stored image row, with no scientific flip or transpose. A point reads
`D[row,column,:]`. In the current display's image-local coordinates, valid positions
satisfy `0 <= x < width` and `0 <= y < height`; select `column=floor(x)` and
`row=height-1-floor(y)`. Pixel centers are `(column+0.5,height-row-0.5)` in this
display convention. Check bounds before converting: a small negative coordinate
must not truncate to zero. The outer upper/right boundary is excluded; integer
array coordinates from zero through `size-1` are included. Selection rounding
does not use nearest-even rounding. All selection modes use the same inverse
display transform; presentation changes must preserve the selected array pixel.

**Evidence:** Offscreen real-Qt tests verify the asymmetric point, fixed-frame
line and scene-to-image mapping at selected coordinates; see the defect ledger.
Phase 4 still verifies physical pointer behavior, pixel boundaries and display
transform variants. Those broader desktop checks remain pending. No physical pixel size or orientation metadata is invented.

## SC-FRAMES: filenames and axes

**Observed:** loaders sort filenames lexically; raw ignores dotfiles but image
loading does not. The GUI constructs energy from frame count with cumulative
two-decimal rounding, ignoring `Max`. Time is `k*time_step`.

**Intended:** select regular, non-hidden files of the configured format; do not
recurse or treat subdirectories as frames. Sort by case-sensitive filename lexical
order, preserving the historical order rather than introducing natural sorting.
Consequently `1.dat,10.dat,2.dat` remain in that order. Missing numeric suffixes
do not imply missing measured frames or create synthetic data. Record ordered
relative filenames alongside frame indices and axes. Case-insensitive suffix
recognition does not change case-sensitive filename ordering.

For energy scans require finite `Min`, `Max`, and strictly positive `Step`.
`(Max-Min)/Step` must be a nonnegative integer within `1e-9` in dimensionless
step units; require exactly that integer plus one selected frames. Validate the
ratio is finite before integer conversion. Reject zero/negative steps, decreasing
ranges, non-integral ranges and count mismatch with an actionable error. A
single frame may have `Min=Max` with positive step. Do not silently trim/pad or
reinterpret the known 100-frame/101-position generated samples. Construct
`energy[k]=Min+k*Step` in float64 without cumulative rounding; format only for
display. Preserve one filename per axis sample.

Time scans use finite positive seconds per frame and `time[k]=k*time_step` with
zero origin. Omitted `Time Series` means false; an omitted `Time Step` for a true
time scan means 1.0 seconds for legacy compatibility. Time frame count comes from
the files; unused legacy energy fields do not constrain a time scan. Keep
`Temperature` and generic external-parameter abstractions outside confirmed scope.

**Pending:** negative-step scanning is not supported by this initial contract;
Phase 3 may propose an explicit extension only with real data/use-case evidence.
Phase 4 must display and export the same selected axis for existing time actions.

## SC-READERS: formats, precision and raw boundaries

**Observed:** package raw suffixes are case-insensitive DAT; legacy stack raw uses
lowercase `.dat`. Package images allow PNG/TIFF but omit TIF/JPEG. Legacy image
helpers accept configured suffixes and decode through Pillow `convert('L')`.
Constants use big-endian `M`, whereas raw readers and user instructions use `B`.

**Intended:** accept `.dat`, `.tif`/`.tiff`, `.png`, `.jpg`/`.jpeg` suffixes
case-insensitively. TIFF aliases form one family and JPEG aliases another; mixed
aliases of the selected family are included in lexical order. Select a single
format family per configured stack. Accept only raw unsigned 8- or 16-bit pixels,
positive integral width/height (not bool), and `L`/`B` byte order. `M` is an
inconsistent enum, not an additional raw-reader contract; reject it clearly.
Derive dtype from declared encoding, never from observed maximum pixel value.

Lossless unsigned grayscale 8/16-bit TIFF and PNG retain every pixel value.
JPEG is a supported lossy 8-bit input; its expected values are the decoded values,
not pre-encoding pixels. Preserve these existing Pillow `convert('L')` behaviors
for decoded 8-bit color/bilevel modes. Alpha is discarded, never composited over
an invented background; fully transparent stored pixels still contribute their
stored intensity. Palette indices are color references, not detector intensities.

| Decoded mode | Compatibility rule | Independent tiny input → expected grayscale values |
| --- | --- | --- |
| `L` | Preserve unsigned 8-bit grayscale | `[0,17,255]` → `[0,17,255]` |
| `1` | Preserve bilevel conversion to 0/255 | `[0,1]` → `[0,255]` |
| `RGB` | Preserve Pillow luminance conversion (rounded `0.299R+0.587G+0.114B`) | Red, green, blue primaries → `[76,150,29]` |
| `P` | Expand palette colors, then luminance; ignore palette transparency | RGB-primary palette, indices `[0,1,2,0]`, transparent index 0 → `[76,150,29,76]` |
| `RGBA` | Discard alpha, then apply the RGB rule | `(255,0,0,0)`, `(255,0,0,255)`, `(0,0,255,128)` → `[76,76,29]` |
| `LA` | Retain L and discard alpha | `(17,0)`, `(17,255)`, `(240,128)` → `[17,17,240]` |
| `CMYK` | Preserve Pillow's decoded CMYK-to-luminance conversion for accepted TIFF/JPEG; no new color-management transform | White `(0,0,0,0)`, black `(0,0,0,255)`, red `(0,255,255,0)`, cyan `(255,0,0,0)` → `[255,0,76,179]` |

The color/bilevel examples were executed on 2026-12-02 with isolated Python
3.15.2 and Pillow 13.0.0: create `Image.new(mode,(N,1))`, assign the listed
values with `putdata`, call `convert('L')`, and compare every pixel to the literal
expected list. For P, set the first three palette entries to RGB primaries and
`image.info['transparency']=0`. All listed conversion expectations passed; they
are hand-derived primary-color/alpha-discard examples, not an oracle obtained by
comparing the two readers. This checks Pillow conversion only, not encoded-file
or GUI acceptance. Phase 3 adds container round-trips and reader regressions.

Native unsigned 16-bit grayscale is identified from source encoding, even when a
decoder represents it using mode `I`; never infer signedness or bit depth from
maximum pixel value alone. Reject signed/floating encodings, multichannel
high-depth data and multi-frame containers until a separate precision contract
is reviewed. Other decoded modes, including `PA`, `YCbCr`, `HSV` and `LAB`, are
deferred and must produce an explicit unsupported-mode error rather than an
unreviewed conversion. These exclusions narrow incidental legacy decoder
acceptance and must be disclosed with the Phase 3 reader change.

For headerless raw data with known metadata require exact payload bytes
`height*width*(bits/8)`. Where an independently known header length exists, require
exact total length. For the legacy opaque-header path, infer the leading header
as total length minus payload and read the remaining bytes; reject a negative
length. This is compatibility with an opaque prefix, not instrument-header
validation. A truncated payload accompanied by enough header bytes, or smaller
wrong dimensions, can still appear valid. Tests must expose that ambiguity;
without independent header metadata no generic reader can claim to detect it.
Require equal shapes and compatible decoded dtype across a stack, never partial
success or frame omission.

**Pending:** Phase 3 chooses the explicit API for known header length versus legacy
inference. No new instrument-header parser is required. Multi-frame TIFF reading
is unverified and excluded from the supported single-file/single-frame contract.

## SC-EXTRACT: points, regions, beams and backgrounds

**Observed:** rectangles and LEED windows include both endpoint pixels but divide
by differences between endpoints. Beam averaging gives each beam curve equal
weight. Active background generation makes six windows at 60-degree intervals;
export groups them using incorrect flat-list offsets for later beams.

**Intended:** normalize rectangle corners by per-axis min/max, then include both
endpoints. Single-pixel and full-frame regions are valid. Mean is float64 sum
divided by the actual count `(row_max-row_min+1)*(col_max-col_min+1)`; sum remains
a distinct reference quantity, not a new GUI mode. A LEED center/radius selection
includes `(2r+1)^2` pixels. Validate integral nonnegative radius and reject any
selection extending outside the frame; do not clip it or permit NumPy negative
index wrapping. Preserve per-selection radius when configuration changes.

Average beam means with equal weight, independent of differing window areas.
Keep beam IDs and each beam's six ordered background IDs together. Background
order is ascending `k=0..5` at angle `pi/2+k*pi/3` in array `(column,row)`
coordinates; use the same geometry for overlays through the display transform.
Preserve existing center construction with integer truncation of nonnegative
array coordinates, buffer 10 and `r2=floor(floor(2r/3)/2)`. Require beam drawing
span `2r >= 10` for this existing automatic layout. Validate all resulting
background bounds before committing any selection. Changing/deleting beams must
invalidate their backgrounds and saved average. Export beam `i` with its own
backgrounds in order, never another beam's windows. No automatic subtraction is
part of PLEASE's supported workflow.

**Pending:** Phase 4 checks overlay correspondence and cache/selection lifecycle.
Any revised background placement needs independent comparison and review; the
inactive alternative placement algorithm is not a second promised method.

## SC-LINES: directed fixed-frame profiles

**Observed:** `bline` returns ordered `(column,row)` points; negative horizontal or
vertical directions have a signed loop bound. Profiles sample the current frame
and use `0..N-1` as the distance axis.

**Intended:** include both endpoints in click order, including reverse horizontal
and vertical lines, all octants, and the same-point case (one sample). Reject
out-of-frame endpoints. Retain the existing Bresenham nearest-pixel rule for
non-axis-aligned lines: traverse the major axis from start to finish, initialize
the error accumulator to `floor(major_length/2)`, add minor length on every step,
and advance the minor axis when the accumulator reaches the major length. This
settles ties without promising reversal symmetry for tied diagonals. Axis values
are sample indices in arbitrary units, not calibrated physical distance. Extract
the frame current at extraction time; optional smoothing applies along the
profile's samples. Raw profile values remain separately available.

## SC-TRANSFORMS: smoothing and normalization

**Observed:** five window choices share `LEEMFUNCTIONS.smooth`; odd lengths round
up. The helper reflects data asymmetrically and trims an even-window convolution.
LEEM hover divides by maximum before smoothing. Pinned/region/LEED curves and
exports do not normalize. The hover cache inherits raw dtype and is not
invalidated by the reflectivity toggle.

**Intended:** perform reductions, smoothing and normalization in float64, keeping
raw integer intensities unchanged. For smoothing accept a finite, nonempty 1-D
curve and integral length, excluding bool. Round an odd request up by one and
require effective even length `4 <= L <= N`. Reject other types, nonfinite input,
unknown windows and short curves with an explicit error, preserving existing
plots until the GUI can report it. Use names `flat`, `hanning`, `hamming`,
`bartlett`, `blackman`; normalize weights by their sum.

Preserve the existing valid-input edge/alignment rule: prepend `x[L-1:0:-1]`,
append `x[-1:-L:-1]`, perform valid convolution with normalized symmetric weights,
and retain samples `[L/2-1:-L/2]`. The repeated last endpoint is intentional
compatibility here; changing it needs a separate scientific proposal. Result
length equals input length. Apply smoothing once to each final extracted curve;
for averaged beams reduce first, then smooth the average.

Reflectivity remains a **LEEM hover display-only** option. For a finite
nonnegative raw curve divide by its raw maximum, then optionally smooth. An
all-zero curve returns finite zeros; reject nonfinite or negative input in this
unsigned-intensity workflow. This does not add LEED reflectivity or normalized
exports. Cache identity must include data, pixel, normalization state and
smoothing window/length; changing any setting must not reuse stale values.
Cached and uncached transformed values must agree in float64.

## SC-TIME-OUTPUT: axes and files

**Observed:** LEEM hover/regions and navigation use time; pinned curves, LEED
extraction/averaging and exports use energy. LEED initial title is always eV and
reloading an energy scan does not clear its time flag. Worker text output writes
`E\tI`, iterates the axis, and serializes values with `str`.

**Intended:** existing energy/time analysis actions must use the same frame-axis
pairs for image titles, hover, pinned points, rectangular means, LEED means,
averages and their existing exports. Fixed-frame line profiles retain sample
index as their axis. Switching datasets resets axis type and stale selections.
Time support is a correction to an existing advertised workflow; acceptance
requires each action independently, not just a Time Series flag.

Retain two tab-separated columns and one header line. Energy header remains
`E\tI` (energy in eV, intensity in arbitrary detector units); time header becomes
`t\tI` (seconds, same intensity units). Document the deliberate header change
for downstream scripts; do not continue labeling seconds as energy. Require
equal nonzero axis/intensity lengths before writing, with exactly one row per
frame. Preserve fractional values, use float64-round-trippable formatting
(17 significant decimal digits is sufficient), no fixed two-decimal truncation.
Export raw or once-smoothed values according to output settings; reflectivity
is not exported. A saved average must reflect current selections.

Preserve historical zero-based filename structure: LEEM points and LEED beams
without backgrounds use `<stem><i>.txt`; average uses `<stem>.txt`; background
mode uses `<stem>beam_<i>.txt` and `<stem>beam_<i>bkgd_<j>.txt`, `j=0..5`.
Associate rows with the ordered frame manifest and selection identities in
evidence records; adding columns/sidecars to ordinary output is not required.

**Pending:** Phase 4 verifies path dialogs, cancellation and write failures without
partial success; Phase 5 documents the time header and corrected results. Region
and line text export remain outside existing scope.

## SC-CONFIG: compatibility and validation

**Observed:** legacy YAML uses nested `Experiment`, `Image Parameters`, and
`Energy Parameters`; `Bit Size` is read even for image data. Missing time keys
default, other absent keys may leave partly mutated state. Unsafe YAML tags are
not explicitly excluded by the parser.

**Intended:** retain the nested schema and legacy omitted-time defaults. Parse
safe YAML mappings; reject object-construction tags, empty documents, invalid
types, unknown experiment/data/format/byte-order values, invalid dimensions,
nonfinite numeric settings and absent required values before replacing state.
Require actual booleans for Time Series; strings such as `"false"` are invalid.
Raw-only bit/order fields are optional and unused for image loading; time scans
need no meaningful energy range. GUI-generated YAML must round-trip paths and
names with quotes safely. Missing files and directories are recoverable failures.
The partial PEEM shim is recorded separately and must not silently become a
fully supported experimental type merely because the parser accepts its name.

**Pending:** Phase 3 defines structured errors and warns on unknown extra keys
without treating them as supported settings. Phase 4 preserves previous valid
state on any failure. PEEM and conversion utilities retain their inventory
dispositions pending targeted evidence.

## Independent expectations and tolerance rationale

These are hand-derived answers, not outputs copied from production code:

| Fixture/operation | Independent expectation | Comparison |
| --- | --- | --- |
| uint16 `[[0,1,255],[256,4096,65535]]` through lossless raw/TIFF/PNG | Every original value retained; an all-zero uint16 image stays uint16 | Exact pixel values, declared bit depth and shape |
| `D[r,c,k]=100*k+10*r+c`, shape `(3,4,4)`, point `(2,3)` | `[23,123,223,323]` | Exact values and order |
| Inclusive rows 0–1, columns 1–2 of D | Sums `[26,426,826,1226]`; means `[6.5,106.5,206.5,306.5]` | Exact sums; float rule below for means |
| Radius-one 3×3 ones | Sum 9, mean 1; historical denominator 4 predicts 2.25 | Reproduced by real Qt6 extraction and export; see PHY-002 ledger |
| `(3,1)` → `(0,1)` | `[(3,1),(2,1),(1,1),(0,1)]` | Exact indices/order |
| Four frames, min −0.1 and step 0.1; time step 0.25 | `[-0.1,0,0.1,0.2]`; `[0,0.25,0.5,0.75]` | Axes: `rtol=0`, `atol=1e-12` in eV or seconds |
| Normalize `[2,4,1]`; normalize zeros | `[0.5,1,0.25]`; zeros | Float rule below and all finite |
| L=4 flat smoothing of `[0,1,2,3,4,5]` | `[1,1,1.5,2.5,3.5,4.25]` | Float rule below |
| L=4 Hanning/Bartlett/Blackman of same ramp | `[0.5,0.5,1.5,2.5,3.5,4.5]` | Float rule below, including tiny Blackman endpoint weights |
| L=4 Hamming weights | `[4/85,77/170,77/170,4/85]`; apply to independently extended windows | Float rule below |

Use exact equality for lossless integer reads, indices, filename order and row
counts. For the small deterministic float64 reduction/smoothing/normalization
fixtures use `rtol=1e-12`, `atol=1e-12` in intensity units (dimensionless for
reflectivity). This bounds small rounding differences from a handful of float64
operations and trigonometric window coefficients while rejecting integer
truncation, percent-level area errors and alignment shifts. Absolute tolerance
protects expected zeros; relative tolerance alone cannot. These are regression
tolerances, not instrument uncertainty estimates. Large-data error accumulation
requires a separately justified operation-specific bound before acceptance.
Independently parsed exported float64 numbers must round-trip the chosen values;
scientific comparison to hand answers uses the same per-operation tolerance.

The contract and compatibility policy require independent review before any
output-changing PR. Runtime evidence, test counts and reviewer disposition are
recorded by the implementing branches; this document alone does not claim that
the Phase 1 completion gate or later scientific corrections have passed.

## Phase 1 evidence boundary

The [reconciled ledger](known-defects.md) links exact executed nodes and recorded
expected/observed values for reader, configuration, numerical, real-Qt and file
export checks. It supersedes earlier static-only status for those reproductions.
The [acceptance mapping](phase-1-acceptance.md) separates available evidence from
final integration/review gates. No scientific correction is implemented here.
The current-dependency/PyQt6 baseline follows the owner's explicit instruction;
PyQt5 must not be reintroduced to reconstruct the historical environment.
