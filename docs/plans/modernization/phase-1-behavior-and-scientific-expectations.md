# Phase 1: Establish behavior and scientific expectations

Status: implementation evidence assembled; final integration and reviews pending. Updated: 2026-12-02.

See the [requirement acceptance mapping](../../modernization/phase-1-acceptance.md)
for executed evidence and remaining gates. The owner approved corrected scientific
defaults with explained before/after release notes and required current dependencies
without PyQt5. The current Qt6 baseline supersedes the historical-runtime attempt;
scientific algorithm corrections remain outside Phase 1.

Parent: [PLEASE modernization plan](../modernization.md). Next: [Phase 2](phase-2-runtime-and-tooling.md). Scientific implementation: [Phase 3](phase-3-typed-scientific-modules.md).

## Outcome and scope

Create a defensible baseline for existing LEEM and LEED workflows before changing runtime, architecture, or numerical results. The output is a workflow inventory, an executable characterization suite, independently calculated scientific expectations, and a recorded compatibility policy. Historical behavior is evidence, not automatically the correct answer.

Preserve hover curves, point selections, rectangular extraction, fixed-frame line profiles, LEED beam and background selection, averaging, smoothing, normalization where implemented, frame navigation, experiment configuration, existing time-series behavior, and text export. Classify PEEM and conversion utilities explicitly; neither advertised intentions nor unfinished code automatically become new feature commitments.

Do not fix scientific algorithms in this phase. Isolate any minimal startup repair from characterization work, and put numerical corrections in separately reviewable Phase 3 changes. Baseline investigation may overlap the smallest Phase 2 runtime repair if historical dependencies cannot run.

## Starting evidence and limits

Inspection was against `codex/modernize-python` at `3857750fe94732222ed0c502215ad8dad6cb3c54`, containing the parent plan atop baseline `aaea79bcf05beea5f60a3a160f2f653476d833ac`. These are source observations, not successful application runs:

| Evidence | Consequence for investigation |
| --- | --- |
| [Legacy scientific helpers](../../../source/LEEMFUNCTIONS.py) import PyQt5; [package readers](../../../please/io/readers.py) coexist with them. | Test both implementations until an explicit migration decision retires one. Importing the legacy helper is not yet Qt-independent. |
| `read_img` and `read_image_data` call `convert('L')`; [legacy tests](../../../source/tests.py) mark the 16-bit TIFF case as an expected failure. | Test pixel values above 255, not just dtype or shape. Existing expected failure documents a defect; it does not constitute present-day reproduction. |
| `extractLEEMWindows`, `processLEEDIV`, `averageLEEDIV`, and `outputIV` in [the GUI](../../../source/please.py) include slice endpoints but divide by endpoint differences. | Reproduce the area mismatch with known constant and asymmetric regions before changing results. |
| [Bresenham helper](../../../source/bline.py) uses signed `w + 1` / `h + 1` in its horizontal/vertical loops. | Check reversed lines; a static reading suggests they return only the starting point. |
| LEEM hover uses `timelist`, while pinned curves and export use `elist`; LEED extraction also uses `elist`. | Inventory time-series support per action, not just per experiment flag. |
| [Package constants](../../../please/constants.py) allow `TIFF` but omit `TIF`, and declare byte order `M`; the raw reader and YAML instructions use `B`. Legacy image callers mention JPEG. | Establish the actual accepted suffixes, spelling, case, and byte-order contract from both code and user-facing workflows. |
| [Experiment parser](../../../source/experiment.py) uses `yaml.load`, fills mutable attributes progressively, and defaults missing time settings. | Record malformed-file behavior and backward compatibility before replacing parsing. |
| [Worker export](../../../source/qthreads.py) writes `E\tI` and iterates the energy axis. | Determine numeric precision, filenames, axis-length behavior, and time-axis correctness. |

A read-only probe of the planning shell found Pillow and PyYAML available, but no NumPy, pytest, Qt binding, or Traits. No application or numerical test suite was executed for this document. A future isolated baseline attempt must record its own environment and actual results.

## Entry conditions and implementation sequence

### 1. Record the baseline and execution environment

1. Confirm branch, commit, working-tree status, and unrelated changes. Use short-lived topic branches targeting `codex/modernize-python`; do not discard user work.
2. Create proposed evidence file `docs/modernization/baseline.md` with OS/architecture, Python, dependency versions, commands, output locations, and known environment limits.
3. Attempt the documented legacy launcher in an isolated environment using the historical dependency declarations as evidence. Time-box compatibility investigation to one documented environment attempt plus a targeted retry for an identified fix; avoid an unbounded dependency archaeology project.
4. Record startup, one LEEM import, one LEED import, extraction, export, and shutdown if possible. Capture screenshots and actual numerical output, with fixture and selection identities.
5. If launch is blocked, record the exact exception and dependency/import cause. Run independently callable tests where possible. Create a bounded Phase 2 repair item and leave GUI baseline checks visibly pending; do not report a blocked startup as a pass or block all fixture design on it.

Verification: another developer can reconstruct the attempted environment and reproduce its success or named blocker without modifying their global Python installation.

### 2. Build the supported workflow inventory

Create `docs/modernization/workflow-inventory.md`. Each row needs a stable ID, UI/menu entry or CLI, code symbol, input, expected output, current evidence, target disposition, verification method, and owning phase.

Include at least:

| Workflow family | Required distinctions |
| --- | --- |
| Configuration and loading | YAML file loading and GUI-generated YAML; raw `.dat` and image stacks; LEEM versus LEED; empty directories, mismatched frames, and unsupported settings. |
| LEEM | Hover, pinned point curves, rectangular means, line profiles, clear/undo behavior where implemented, and arrow-key frame navigation. |
| LEED | Adjustable beam windows, individual extraction, averaging selected beams, active six-window automatic background selection, and separate beam/background exports. |
| Transformations | Each of the five smoothing windows; odd-length adjustment; reflectivity normalization; transform order; plot versus export behavior. |
| Axes | Energy and time labeling in image titles, live/pinned curves, regions, averaging, and files. |
| Peripheral behavior | PEEM's current path; `process_ascii.py`, raw conversion helpers, and inactive alternative background code. Classify each as supported, incomplete, obsolete, or investigation pending. |

Reconcile [README](../../../README.md) and [usage instructions](../../../USAGE.md) with source and runtime observations. For example, usage explicitly says background curves are exported for later subtraction; do not add an automatic subtraction algorithm merely because another description implies one. The active menu connects `LEEDAutoBackgroundSelection2`; the older alternative is not a second promised workflow.

Verification: every confirmed-scope workflow has an implementation entry and an acceptance route; every discrepancy has a disposition rather than disappearing from the inventory.

### 3. Make representative fixtures portable

Create `docs/modernization/fixtures.md` and a proposed `tests/fixtures/` layout with metadata and small deterministic generators. Use temporary directories for generated images, raw files, YAML, and exports. Do not run the existing [path-rewriting script](../../../TestData/config_test_data.py) against committed sample YAML during tests.

Inventory the repository samples separately from tiny CI fixtures:

| Existing source | Observed inventory | Planned use |
| --- | --- | --- |
| [LEEM experimental sample](../../../TestData/ActualDatasets/LEEM/Experiment.yaml) | 300 `.dat` frames; YAML specifies 600 × 592, 16-bit, little endian, −9.9 to 20.0 eV in 0.1 steps. | Non-square orientation and real-data integration; directory also contains a `png` subdirectory, which is not a raw frame. |
| [LEED experimental sample](../../../TestData/ActualDatasets/LEED/Experiment.yaml) | 260 `.dat` frames; YAML specifies 544 × 576, 16-bit, little endian, 20.0 to 149.5 eV in 0.5 steps. | Beam/background selection, frame correspondence, and representative loading. |
| [Generated LEEM sample](../../../TestData/TestDataSets/LEEMTestData/Experiment.yaml) and [generated LEED sample](../../../TestData/TestDataSets/LEEDTestData/Experiment.yaml) | Each has 100 raw frames, while YAML says Min 0, Max 100, Step 1. | Expose the endpoint/count discrepancy; do not silently use these YAML values as a correctness oracle. |
| [Package reader fixtures](../../../please/io/tests/data) | One raw frame and one PNG; existing tests expect 600 × 592. | Preserve useful reader regressions and verify whether image encoding preserves the raw frame's values. |

Record file selection, shape, dtype, byte order, hashes, source/provenance, reuse permission or uncertainty, selection coordinates, axis settings, and expected results. A copied subset needs corresponding axis metadata. Generate local YAML copies referencing absolute temporary/sample paths so repository relocation and execution from another working directory work.

No additional graduate-school data is required. Public data may supplement coverage after format, provenance, and reuse review; it must not become a network dependency of ordinary tests.

Verification: fixtures load from a clean relocated checkout, produce stable identities/results, and leave tracked sample files unchanged.

### 4. Record scientific contracts and compatibility decisions

Write `docs/modernization/scientific-contract.md`, reviewed before any output-changing PR. Every item must distinguish observed behavior, intended rule, and unresolved decision:

- **Array and coordinates:** retain `(height, width, frame)` as the initial canonical stack convention; row zero is the first stored image row. Define the display-to-array mapping, pixel-center rounding, boundary exclusion, endpoint inclusion, and line direction. The existing display flip/transposition is presentation logic, not permission to reorder scientific data.
- **Frame ordering and axes:** define deterministic filename ordering and its compatibility with current lexical sorting. Resolve unpadded names, missing frame numbers, suffix aliases, hidden files, energy endpoints, non-integral ranges, negative or zero steps, and metadata/frame count mismatches. Preserve a trace from every axis sample to its input filename.
- **Readers:** raw 8/16-bit unsigned data, `L`/`B`, dimensions, inferred header bytes, and truncation rules; grayscale image precision; accepted TIFF/PNG/JPEG variants and any color-to-grayscale behavior actually in use. Do not imply generic raw-header inference validates arbitrary instrument headers.
- **Extraction:** define point curves, inclusive user-selected rectangle semantics, sum versus mean, equal-weight versus area-weighted beam averaging, edge-region rejection or clipping, and background-to-beam association. Recommended means divide by the number of included pixels; decide and record this before correction.
- **Line profiles:** define included endpoints, ordering, and the existing sample-index distance axis. Do not introduce physical distance calibration without supporting metadata and separate scope agreement.
- **Transforms:** define float output dtype, valid smoothing lengths and windows, edge extension/alignment, odd-window behavior, normalization denominator, zero/nonfinite handling, transform order, and whether normalization is display-only or exported. Preserve raw intensities separately.
- **Time series:** define zero origin, units in seconds, legacy omitted-key defaults, and which actions support time axes. A corrected existing time workflow must use the same axis in plot and export.
- **Text output:** define header/units, row count, precision/tolerance, filenames, background order, and transformed-versus-raw values. Record any downstream compatibility impact of changing the historical `E` header for time data.

Owner-approved policy (2026-12-02): corrected scientific defaults with explicit before/after release notes and reproducible fixtures. The scientific contract records this decision; individual implementations still require review. A historical compatibility mode requires a concrete user need and bounded tests; do not build one speculatively. Unknown behavior may be deferred only with an owner/phase and an explicit effect on release claims.

### 5. Introduce independent characterization and defect tests

Proposed suites are `tests/characterization/` and `tests/scientific/`; Phase 2 will wire them into maintained pytest/CI configuration. Retain useful assertions from `please/io/tests/` and `please/model/tests/`. Replace source-tree temporary fixtures and shape-only confidence with value checks where relevant. Once introduced, run `python -m pytest tests/characterization tests/scientific` in the recorded isolated baseline environment and record collection/pass/fail/expected-failure counts. Do not require Phase 2's final uv metadata before any regression checks can run.

| Case | Independently checkable expectation |
| --- | --- |
| Raw/image fidelity | A 2 × 3 unsigned 16-bit image containing `[[0, 1, 255], [256, 4096, 65535]]` retains every value through accepted raw/TIFF/PNG readers. Test both raw byte orders, header/no-header, and all-zero images; reject files shorter than the required payload and lengths/dimensions inconsistent with independently known metadata. Never infer dtype from maximum pixel value. |
| Non-square stack | Define `D[row,col,k] = 100*k + 10*row + col` with shape `(3,4,4)`. Point `(row=2,col=3)` yields `[23,123,223,323]`, distinguishing row/column swaps and frame ordering. |
| Region inclusion | Inclusive rows 0–1 and columns 1–2 of `D` give means `[6.5,106.5,206.5,306.5]` and sums `[26,426,826,1226]`. Test reversed corners, single pixel, full frame, and each invalid boundary. |
| Area defect | For a constant-one 3 × 3 LEED window with radius 1, intended mean is 1 and sum is 9. The source expression divides by 4 and predicts 2.25; label this a hand calculation until reproduced through the actual callable path. |
| Lines | `(3,1)` to `(0,1)` must include four pixels in that order; test reverse vertical, diagonals in every octant, same-point selection, and endpoints at edges. |
| Axes | Four frames at Min −0.1, Step 0.1 pair with `[-0.1,0,0.1,0.2]`; time step 0.25 gives `[0,0.25,0.5,0.75]`. Add count mismatch and a 0.005 energy step to expose cumulative two-decimal rounding. |
| Smoothing | Constant input remains constant within recorded float tolerance. Hand-calculate a short ramp and impulse for each accepted window/edge rule; verify output length, alignment, endpoints, odd/even lengths, too-short input, and invalid parameters. |
| Normalization | Positive `[2,4,1]` yields `[0.5,1,0.25]`; an all-zero curve follows an explicit finite-result or error policy. Check toggling normalization/smoothing does not reuse results with obsolete settings. |
| Export | Parse generated tab-delimited files independently and compare every axis/intensity value, row count, header, smoothing choice, and beam/background association. Include fractional means to detect integer truncation. |
| Configuration | Legacy omitted time flags, image configs without raw-only settings, invalid booleans/types, unknown enum values, zero dimensions/step, unsafe YAML tags, missing files, and empty input produce the recorded outcome. |

Expected answers must come from fixture construction, hand calculation, or a separately reviewed reference computation. Comparing two production implementations alone is insufficient. Require exact equality for lossless integer reads and index/order checks; establish justified per-operation floating tolerances, with explicit absolute tolerance near zero, before accepting transformed results.

The existing raw reader infers header length by subtracting the configured payload size from the file length. With an opaque header and no independently known length, truncated data or incorrectly smaller dimensions can still leave enough bytes and be misinterpreted as valid payload. Document this residual ambiguity in the format contract and tests; do not claim arbitrary corruption detection or add a new instrument-header parser to this phase.

Create `docs/modernization/known-defects.md` with stable defect IDs, source locations, reproduction commands, intended versus observed output, status, owner phase, and affected workflows. Use narrowly scoped strict expected failures only for reproduced defects; an unexpected pass must prompt review. Do not add blanket skips or encode an incorrect legacy value as the desired scientific result.

### 6. Record desktop and performance baselines

For supported representative datasets, record load time, peak memory, hover response, region/average time, export time, and shutdown behavior, alongside hardware, frame counts, and active settings. Do not invent performance thresholds from static inspection. Select measurable Phase 4 budgets from actual observations and user needs; record unavailable measurements and their follow-up route.

## Suggested PR boundaries and deliverables

1. Baseline report, workflow inventory, fixture manifest, and unresolved-decision register.
2. Portable fixture setup plus retained passing regression tests; no numerical changes.
3. Scientific contract, independent expected results, reproduced-defect tests, and compatibility decision.

The proposed evidence documents above are execution deliverables, not files claimed to exist now. Each PR records the baseline commit, exact check commands, results, and remaining blockers. Phase 2 owns dependency/startup repairs; Phase 3 owns scientific correction PRs; Phase 4 owns full desktop reliability acceptance.

As baseline checks become runnable, update [AGENTS.md](../../../AGENTS.md) with their verified setup, working directory, collection/execution commands, and any known failures. Link to the baseline/fixture records for detail; leave future uv/Ruff/ty commands in the plans until Phase 2 establishes them.

## Completion gate

- [ ] Workflow inventory covers every confirmed workflow and assigns all uncertain/documented-only behavior a disposition and verification route.
- [ ] An isolated baseline attempt has reproducible logs; any unavailable GUI session has a specific repair/follow-up item rather than a claimed pass.
- [ ] Small fixtures and selected repository samples are portable, versioned/described, and require no edits to tracked sample configurations.
- [ ] Initial characterization tests actually execute: retained valid cases pass; reproduced defects have strict, individually explained expected failures; runtime-blocked cases are listed separately.
- [ ] Scientific contract explicitly settles coordinates, frames/axes, reduction semantics, transforms, supported formats, time-series scope, and export behavior needed by the next implementation step.
- [ ] The scientific compatibility policy and numerical tolerance rationale are reviewed and recorded; proposed corrections have independent expected answers.
- [ ] Known defects identify reproductions or explicitly remain static suspicions; each has an owning phase and a test/remediation route.
- [ ] Baseline performance evidence or a dated Phase 2 measurement follow-up exists for setting Phase 4 budgets.
- [ ] `AGENTS.md` records the runnable baseline checks and their prerequisites/limitations; another contributor can follow them without relying on unimplemented Phase 2 tooling.

Phase 1 can hand a documented historical-runtime blocker to Phase 2, but cannot call nonexecuting tests successful or authorize output changes while their scientific contract remains undecided.
