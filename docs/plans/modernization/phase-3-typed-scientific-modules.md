# Phase 3: Consolidate typed scientific modules

Status: implementation plan; no phase acceptance has been claimed. Updated: 2026-12-02.

Parent: [PLEASE modernization plan](../modernization.md). Prerequisites: [Phase 1](phase-1-behavior-and-scientific-expectations.md) and [Phase 2](phase-2-runtime-and-tooling.md). Desktop follow-through: [Phase 4](phase-4-desktop-reliability.md).

## Outcome and boundaries

Move the maintained scientific behavior behind small typed interfaces that run without Qt. The GUI, workers, plots, and exports must use these implementations. Correct reproduced scientific defects under the recorded Phase 1 policy, with independent numerical checks and explicit explanations of changed results.

This is consolidation of current workflows. Do not add new experiment types, automatic background subtraction, fitting, new instrument formats, physical-distance calibration, or a general plugin framework. Keep runtime/dependency upgrades separate from extraction and numerical corrections. Phase 4 owns worker lifetime, cancellation UX, scene-item mapping, and full interaction reliability; this phase supplies validated data/results and error boundaries for that work.

## Entry conditions

- Phase 1's `docs/modernization/scientific-contract.md`, fixture manifest, workflow inventory, and defect ledger exist with decisions required for the work being implemented.
- Phase 2 provides a runnable installed application, a selected Qt6 binding, `uv.lock`, pytest, Ruff, and `ty`, plus explicit temporary migration exceptions.
- Representative LEEM/LEED loading and export can be exercised. Outstanding historical-runtime blockers have either been resolved or isolated with sufficient scientific characterization to proceed.
- A numerical change cannot proceed solely on a suspected defect: reproduce it, document an independent expected result, and identify affected downstream data before fixing it.

## Code map and consolidation targets

| Current code | Current concern | Intended disposition |
| --- | --- | --- |
| [Legacy readers and smoothing](../../../source/LEEMFUNCTIONS.py) | Qt import in nominal scientific helpers; image precision loss; directory scanning mixed with decoding; print/`None` error paths. | Move retained behavior into pure package modules, keeping temporary adapters until callers migrate. |
| [Package readers](../../../please/io/readers.py) and [utilities](../../../please/io/utils.py) | Useful raw decoding and extension helpers, but duplicated image conversion and incomplete format validation. | Reuse verified parts; converge to one implementation per operation. |
| [Experiment parser/writer](../../../source/experiment.py), [YAML form](../../../source/yamloutput.py) | Partially populated mutable state; ad hoc serialization; inconsistent required/default settings. | One validated configuration model plus compatible YAML adapter shared by load and save. |
| [Legacy data containers](../../../source/data.py), [package models](../../../please/model/interfaces.py), [image classes](../../../please/model/image.py), [empty experiment subclass](../../../please/model/experiment.py) | Two incomplete model systems; implicit axis/dtype invariants; Traits is not evidence of complete domain validation. | Adopt the smallest typed model that enforces the agreed invariants; retain Traits only if an actual maintained consumer requires it. Coordinate dependency removal with Phase 2 tooling. |
| `extractLEEMWindows`, `processLEEDIV`, `averageLEEDIV`, `outputIV` in [GUI code](../../../source/please.py) | Repeated area reductions; slice/denominator mismatch; separate plot/export calculations. | Shared extraction and transformation pipeline returning the same curve data to both consumers. |
| `handleLEEMMouseMoved`, `handleLEEMClick`, `retrieve_*`, `update_*_img_after_load` | Axis construction, normalization, caching, and extraction embedded in callbacks. | Pure axis/extraction/transform functions; GUI owns event and view state only. |
| [Line helper](../../../source/bline.py) | Direction-sensitive horizontal/vertical loops. | Pure tested line sampling with explicit endpoint/order behavior. |
| [Worker tasks](../../../source/qthreads.py) | Loading, text writing, YAML serialization, and numerical work inside Qt task dispatch. | Workers call pure services and translate their results/errors; no duplicate numerical algorithms. |

Source observations above are not proof that a failing case has been reproduced in a runnable application. Phase 1's defect ledger supplies that evidence.

## Proposed module contracts

Extend the existing `please` package in the `src/please/` layout established by Phase 2. Source links above refer to the inspected baseline; the paths below are proposed implementation destinations, not files already present or a mandate to create abstractions with no consumer:

| Boundary | Responsibilities and invariants |
| --- | --- |
| `src/please/model/experiment.py` | Validated experiment metadata, shape, immutable axis metadata, ordered source paths, and stack association. A stack has `(height,width,frame)` shape; axis length equals frame count. |
| `src/please/io/config.py` | Parse and serialize legacy YAML keys into/from validated metadata, applying only documented aliases/defaults. Configuration errors identify field and source file. |
| `src/please/io/readers.py` | Decode a single raw or image frame with exact supported integer values and explicit errors. Keep filesystem discovery separate from decoding. |
| `src/please/io/datasets.py` | Deterministic discovery, consistent stack construction, frame/axis reconciliation, and provenance. Return only a complete validated result. |
| `src/please/analysis/extraction.py` | Pixel curves, rectangle reductions, beam averages, line profiles, and existing background-region geometry/association where scientifically meaningful. No Qt types. |
| `src/please/analysis/transforms.py` | Smoothing and implemented intensity normalization with documented transform order and float outputs. |
| `src/please/io/writers.py` | Existing curve text output and retained configuration/conversion output, with length/format validation and clear write errors. |
| `src/please/exceptions.py` | A small error vocabulary distinguishing invalid configuration, unsupported format, unreadable/corrupt data, invalid selection/transform, and output failure. Preserve underlying exception context. |

Use explicit `Path`/path-like boundaries, typed configuration and selection values, and array type aliases for raw intensity, float curves, and axes. Type annotations alone do not enforce ndarray dimensions, bounds, or dtype; validate these at input/model boundaries and document them on public interfaces. Do not solve unchecked values with broad `Any`, unchecked casts, or whole-module ignores.

Prefer pure functions for scientific operations and small immutable metadata/result values where useful. Keep Qt scene coordinates, widgets, dialogs, thread objects, and progress-display state outside these modules. Avoid copying the full image stack for every curve or transformation; define ownership/mutability and measure memory impact when replacing caches.

## Ordered work packages

### 1. Establish validated data, selection, and error boundaries

1. Write the model contract and focused invariant tests before moving callers. Preserve initial stack axis order to avoid a simultaneous representation rewrite.
2. Validate nonempty 3-D stacks, positive frame dimensions, agreed raw dtype, finite axes, matching frame/axis counts, and valid experiment/data types.
3. Define selections in integer array coordinates with a single conversion from user endpoint semantics to slices. Define point, rectangle, line, and beam/background association values only where callers need them.
4. Separate configuration parse errors from data-read failures and invalid selections. Error messages carry path/field or selection context; pure modules never print a message and silently return a partial result.
5. Decide reuse/replacement of existing image and Traits models by comparing invariants and actual callers. Retain useful existing model tests while adding behavior/value tests.

Verification: constructing invalid models fails at the boundary; valid non-square stacks keep their data and axis order; importing the pure scientific surface neither imports a Qt binding nor creates an application object.

### 2. Unify YAML parsing, discovery, and axes

1. Read legacy `Experiment` keys with a safe loader and validate structure/types before constructing a complete model. Preserve documented legacy defaults, including missing time flags, through explicit compatibility tests.
2. Reconcile `.tif`/`.tiff`, PNG, and actual JPEG acceptance; unify byte-order spellings around the contract. The package's `M` constant must not silently displace the documented `B` input.
3. Keep Image configs free of unnecessary raw-only fields. Preserve existing absolute paths; implement only the relative-path behavior recorded in Phase 1, resolving it against a documented base rather than the caller's working directory.
4. Use one deterministic discovery rule, excluding directories/hidden or unrelated files as agreed. Preserve ordering or document a deliberate migration; do not silently switch to natural sorting and relabel historical frame energies.
5. Construct axes from validated values and frame counts without repeated rounded accumulation. Check Min/Max/Step consistency using the agreed endpoint policy; resolve sample YAML mismatches explicitly rather than silently dropping frames or inventing energies.
6. Route the configuration GUI's save/load through the same schema and verify round-trip preservation of values, including quoting, paths with spaces, time settings, and byte order.

Verification: valid legacy configuration files load through temporary portable copies; invalid mappings, unsafe tags, wrong scalar types, missing required data, impossible dimensions/ranges, nonexistent paths, and frame mismatches produce precise errors without partial application state. Energy and time axes follow the same model used by all calculations.

### 3. Consolidate readers without losing precision

1. Reuse `_get_dtype_string` and tail-payload decoding only after independent validation. Validate 8/16-bit unsigned data, positive dimensions, byte order, expected byte counts, and header assumptions before reshape. Always reject total length shorter than the required payload and inconsistencies with independently known metadata/length. With opaque inferred headers, truncation or too-small dimensions can still leave enough bytes; document this residual ambiguity rather than claiming arbitrary corruption detection. A new instrument-header parser is outside scope.
2. Preserve grayscale integer image values and declared precision, including all-zero 16-bit frames; remove `convert('L')` for high-bit grayscale inputs. Handle accepted color/palette images using the explicit contract, without expanding the supported scientific formats implicitly.
3. Close image/filesystem handles deterministically. Reject unsupported dimensionality/modes or inconsistent frame shape/type with the offending filename.
4. Build complete stacks with stable file-to-frame provenance. No partially loaded stack is returned as success.
5. Retire legacy file decoding only after both raw and image callers, workers, tests, and retained conversion tools use the shared implementation.

Verification: the 2 × 3 Phase 1 pixel fixture is exact for raw little/big endian and supported lossless image variants; undersized raw payloads, malformed image encodings, and known metadata inconsistencies fail; non-square shape/orientation and filename ordering remain correct. Repeated reads permit file rename/delete after closing handles on supported platforms. Tests explicitly distinguish detectable length errors from the documented opaque-header ambiguity.

### 4. Extract reductions and fix reproduced defects separately

1. First move valid point extraction and current characterized reductions behind the pure API, preserving output for valid nondefect cases.
2. Reproduce each area mismatch in a focused regression, then fix denominator calculation from actual included pixels under the agreed region semantics. Test LEEM rectangles, LEED beams, background regions, beam averages, and exported curves through the same function.
3. Compute reductions with sufficient accumulation precision and return floating means. A constant region has the same mean regardless of size; a sum scales by pixel count. Do not round fractional results into unsigned image buffers.
4. Define existing beam averaging explicitly: equal weighting of selected beam curves versus area weighting must follow the recorded contract. Reject empty selections, inconsistent axes, and stale region associations.
5. Extract line sampling and fix reproduced reverse-direction failures. Preserve endpoint inclusion and sample-index axis; test all octants and the same-point case.
6. Extract the active background-selection geometry where useful for independent tests; associate each background curve with its beam. Edge/overlap policy follows Phase 1; no implicit NumPy negative-index wrapping. Preserve separate background export rather than adding subtraction.

Verification: compare every result with hand-computed point/rectangle/constant-window/line/beam fixtures. Each corrected defect changes from a strict expected failure to a passing test, and its before/after values appear in the defect ledger and scientific change notes.

### 5. Consolidate transforms and curve output

1. Move the five existing smoothing kernels behind validated named options. Record the exact edge extension, trimming/alignment, length handling, and odd-window rule; any correction needs its own reproduction and numerical-change note.
2. Produce float curves from integer frames. Enforce input dimensionality and finite-value policy; return explicit errors for invalid settings instead of `None` reaching a plotter.
3. Implement the agreed normalization/transform order and zero-denominator behavior. Raw frames remain unchanged. The displayed term “reflectivity” must match the documented intensity rescaling, without introducing an unprovided physical calibration.
4. Return a common curve/result containing axis, intensities, units, selection identity, and relevant transform settings. This can be a small value object; avoid inventing a broad analysis framework.
5. Make plots and exports consume the same resulting values for the same settings. If the contract retains a display-only transformation, record that distinction explicitly and test both products.
6. Replace worker text arithmetic with a writer that validates lengths before opening the destination, writes the agreed header/precision, and reports I/O errors. Phase 4 completes atomic file replacement, cancellation, overwrite dialogs, and batch recovery behavior.
7. Give time-series points, regions, beam averages, and export the model's time axis where supported; do not regenerate an energy axis inside individual GUI handlers.

Verification: constant/ramp/impulse smoothing cases match independently calculated values and lengths; normalization stays finite or raises the specified error on zero/nonfinite input; parse exported files and compare all numeric values and axis units with the curve sent to the plot.

### 6. Migrate callers and retire duplicate paths

1. Migrate load/configuration workers, LEEM hover/pinned/rectangle/line handlers, LEED beam/background/average handlers, and text export in small consumer groups.
2. During migration, temporary adapters delegate to the new modules; they must not preserve a second independent algorithm. Record each adapter, remaining caller, and removal condition.
3. Separate GUI caches from scientific input storage. Cache keys or invalidation must account for dataset, selection, smoothing, normalization, and axis/settings changes; Phase 4 validates full event sequences.
4. Remove unreferenced legacy scientific helpers and duplicated containers only after call-site searches, tests, and installed-application workflows establish replacement. Retained peripheral utilities get a supported or retired disposition consistent with Phase 1.
5. Eliminate migration exceptions for these modules. Run targeted Ruff/`ty` checks and the installed workflow suite; leave no accepted branch where pure APIs are tested but the GUI still computes its old values.
6. Update [AGENTS.md](../../../AGENTS.md) with the resulting module layout and verified scientific/workflow test commands as callers migrate. Refresh test paths and checked scopes when modules move, and link to the exception register rather than keeping a second list of temporary exclusions.

## Verification matrix

All test paths below are proposed. Map case IDs to the Phase 1 fixture manifest and defect ledger. Run pure scientific tests independently from GUI tests, then exercise the installed application on the same fixtures.

| Test group | Minimum acceptance cases and observable results |
| --- | --- |
| `tests/scientific/test_readers.py` | Exact 8/16-bit values, zero-valued 16-bit data, both raw byte orders, headers, non-square shapes, supported suffix variants, malformed images, raw payload shorter than required, known metadata/length inconsistencies, opaque-header ambiguity, mismatched image shapes. |
| `tests/scientific/test_configuration.py` | Legacy defaults and canonical round trip; Image/Raw and Energy/Time conditional requirements; malformed YAML/types/tags, invalid enums/dimensions/steps, path handling, count mismatches. |
| `tests/scientific/test_axes.py` | Filename-to-frame correspondence; four energy values `[-0.1,0,0.1,0.2]`, four times `[0,0.25,0.5,0.75]`, 0.005 energy increments without collapse, and explicit endpoint mismatch errors. |
| `tests/scientific/test_extraction.py` | `D[r,c,k]=100*k+10*r+c` point `(2,3)` gives `[23,123,223,323]`; inclusive rows 0–1/cols 1–2 give mean `[6.5,106.5,206.5,306.5]`; constant 3 × 3 LEED region mean is 1. |
| `tests/scientific/test_regions.py` | Single/full/edge regions, reversed corners, rejected or explicitly clipped bounds, unequal-area beam averaging under the chosen contract, background association, no negative-index wrap or unsigned overflow. |
| `tests/scientific/test_lines.py` | Reversed horizontal/vertical lines include every pixel; all diagonal octants, same-point selection, endpoint order, and bounds follow the contract. |
| `tests/scientific/test_transforms.py` | Five windows, hand-calculated edges/alignment, constant preservation, short/odd/even/invalid lengths, integer-to-float behavior, `[2,4,1]` normalization, zero/nonfinite policy, input immutability. |
| `tests/integration/test_analysis_export.py` | YAML → load → axis → selection → transform → text for LEEM and LEED, energy and supported time cases, average/background output. Independent parsing agrees in every row; no double smoothing or stale curve values. |
| Focused GUI consumer checks | Same known pixel/region reaches the pure API and displayed/exported values agree. A module/call-site search finds no remaining duplicate reader/reduction/transform/export arithmetic in migrated handlers. Full interaction acceptance remains Phase 4. |

Use exact equality for integer decoding, coordinates, ordering, and row counts. Use the per-operation absolute/relative tolerances justified in Phase 1 for floats; tests must distinguish fractional means from truncated values and zero from tiny numerical residuals. Do not compare solely to historical output for a known defect.

After suites are created, the phase evidence records the exact equivalent of `uv run --locked pytest tests/scientific tests/integration/test_analysis_export.py`, the configured locked Ruff/`ty` commands for migrated modules, and an installed LEEM/LEED workflow run. These are planned commands, not validation already performed.

## PR boundaries, evidence, and unresolved decisions

Recommended sequence: model/errors and configuration; reader/discovery consolidation; point/region/line extraction; individual numerical corrections; transforms/writers; GUI consumer migration and duplicate removal. Keep mechanical movement and output-changing fixes in different commits/PRs so scientific review can identify each intentional difference.

Update `docs/modernization/scientific-contract.md`, `known-defects.md`, `fixtures.md`, and the shared validation record as implementation proceeds. Each correction records fixture, previous expression/output, corrected expression/output, affected workflows, tolerances, and a changelog entry suitable for Phase 5.

Decide region reduction/edge policy, filename ordering, energy endpoint rules, transform order/odd-window semantics, normalization export policy, and legacy input aliases before their respective work package. These decisions belong to the Phase 1 contract; unresolved choices must not become silent implementation defaults. Decide final model/Traits reuse after inspecting actual migrated consumers, without changing scientific behavior to fit an incomplete old abstraction.

## Completion gate

- [ ] All maintained scientific operations in the inventory have one typed implementation and explicit dtype/shape/axis/error contracts.
- [ ] Pure configuration, readers, extraction, transforms, and writers import and test without a Qt binding or GUI session.
- [ ] Lossless image/raw fidelity, orientation, frame correspondence, region arithmetic, line direction, transforms, and time/export consistency pass independent expected-value tests.
- [ ] Every numerical correction has a reproduced failing case, reviewed expected result, passing regression, and recorded before/after behavior; known defects have not been hidden by tolerance inflation or broad skips.
- [ ] Valid legacy configurations and supported input formats remain usable, with documented validation/corrections for malformed or ambiguous data.
- [ ] GUI and workers use the verified implementations for LEEM and LEED; plotting and exports derive from the same curve/settings contract.
- [ ] Duplicate scientific algorithms and obsolete adapters are removed; any temporarily retained caller has an explicit Phase 4 issue and cannot bypass corrected calculations.
- [ ] Migrated modules pass agreed Ruff and `ty` checks without blanket ignores; required pure and workflow tests pass in the supported native CI matrix.
- [ ] Representative real datasets complete import → extraction → export, with recorded checks and no unexplained numerical differences from the approved contract.
- [ ] `AGENTS.md` reflects the maintained package layout and runnable scientific/workflow checks; its test paths and lint/type scopes agree with the implementation and CI.

Passing pure tests alone does not satisfy this phase: the installed application must consume the tested calculations, and all intentional output changes must be reviewable.
