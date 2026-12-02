# Phase 4: Restore desktop reliability

Status: implementation plan; no implementation or runtime acceptance is claimed. Updated: 2026-12-02.

Parent: [modernization plan](../modernization.md). Prerequisites: [runtime and tooling](phase-2-runtime-and-tooling.md), [typed scientific modules](phase-3-typed-scientific-modules.md). Next: [package, document, and release](phase-5-package-document-and-release.md).

## Outcome and scope

Make the maintained desktop application complete its supported analyses predictably, remain responsive during substantial work, and recover from errors without mixing experiments, selections, or results. Preserve LEEM hover curves, clicked selections, rectangular extraction, line profiles, LEED beam/background selections and averaging, supported time-series behavior, smoothing, and existing numerical exports. The [Phase 1 inventory](phase-1-behavior-and-scientific-expectations.md) decides which historical behaviors are supported and which require a scientific correction.

This phase integrates and presents Phase 3 scientific results; it does not introduce separate GUI implementations of their calculations. Do not turn unfinished features into requirements: for example, `toggleReflectivity(data="LEED")` currently contains `pass`. Partial PEEM handling and incomplete time-series paths require the Phase 1 disposition before this phase promises support. Do not add new export types merely to make every plotting mode exportable.

## Repository evidence and risks to reproduce

The following findings come from static inspection of the legacy files. They identify targeted checks, not executed GUI test results. Resolve the corresponding paths to their packaged replacements after Phase 2.

| Area | Evidence | Required investigation |
| --- | --- | --- |
| Load state | [`Viewer.load_experiment`, `load_LEEM_experiment`, `load_LEED_experiment`](../../../source/please.py) replace experiment metadata, clear plots, and set flags before a successful result; workers share `self.thread` and callbacks use `self.exp`. | Reproduce failed replacement and overlapping-load sequences; check whether old data appears with new metadata or a late result updates the wrong tab. |
| Success versus termination | Load callbacks and `output_complete` connect to `QThread.finished`; [`WorkerThread`](../../../source/qthreads.py) mainly prints failures and has an array result signal rather than a common success/error/cancel protocol. | Inject failed reads/writes and prove that thread termination cannot be presented as successful work. |
| Navigation | `showLEEMImage` and `showLEEDImage` accept `range(frame_count - 1)`, excluding the final index, while `keyPressEvent` updates the index/title up to that frame. | Reproduce last-frame and single-frame behavior and assert image, index, and label always agree. |
| Coordinates and selections | Hover uses `ImageItem.mapFromScene`, rectangle/line paths use `mapSceneToView`, and click extraction reads `currentLEEMPos` from the last hover event. Overlays are added directly to the scene. | Check non-square images, edges, click without prior hover, pan/zoom/resize, and switching modes mid-selection. |
| Time and plot state | `load_LEED_experiment` sets the time flag without an energy-mode reset; LEEM clicked plots and `outputIV` use energy arrays; LEED extraction also uses `elist`. | Follow the Phase 1 support decision; verify every retained I(t) path and transitions back to I(V), including labels and exports. |
| Derived results | `retrieve_LEEM_data` copies the raw cube into a smoothing cache; hover caches by pixel mask, while normalization and settings can change. `undoLEEDSelection` does not explicitly invalidate every background/average result. | Test cache dtype and invalidation, selection dependencies, and raw-data immutability against Phase 3 oracles. |
| Exports | `outputIV` treats the directory-dialog result as indexable tuple data, duplicates extraction, and starts one thread per output; `output_to_Text` opens destinations directly for writing. | Test actual selected-binding dialog returns, cancel paths, destinations containing spaces/non-ASCII characters, failed writes, partial batches, and consistency with displayed settings. |
| Input validation | `validate_smoothing_settings` and `apply_LEED_window_size` catch `TypeError` around integer conversion; several mode switches use broad exception handling. | Exercise text, empty, zero, negative, and oversize inputs; preserve the previous valid setting on rejection. |
| Shutdown and startup | [`MainWindow.quit`](../../../source/please.py) calls application quit directly; [`main`](../../../source/main.py) includes a sleep-based splash loop and a macOS focus-switch script. | Measure startup and close-during-work behavior; verify focus natively after the Qt migration before retaining or removing platform workarounds. |
| Diagnostics | [`MessageConsole`](../../../source/terminal.py) replaces process streams; [`output_environment_config`](../../../source/configinfo.py) writes environment information. | Ensure errors remain visible when launching without a terminal, diagnostics have a writable destination, and streams/resources are restored on shutdown. |

## Entry gate and decisions

- Phase 2 provides a reproducible installed launcher, one selected Qt6 binding, a working event loop, and a minimal GUI test harness. Its smoke workflow must already load, extract, and export a representative LEEM and LEED dataset.
- Phase 3 provides validated experiment/dataset objects, structured failures, coordinate/region conventions, curve results with axes and units, and shared extraction/transformation/export functions. The numerical oracle tests pass independently of Qt.
- Phase 1 supplies the supported-workflow inventory, scientific compatibility decisions, small fixtures, and baseline measurements. Record unresolved scientific semantics there rather than deciding them implicitly in widgets.
- Before responsiveness changes, record representative dataset sizes, machine/OS information, startup time, load/analysis duration, event-loop delay, and peak memory. Set concrete acceptance budgets from those measurements in `docs/modernization/desktop-performance.md`; no invented timing threshold is part of this planning draft.
- Resolve a bounded interaction policy before implementing jobs: recommended starting point is one active load per tab, serialized export batches, and rejection or cancellation of conflicting actions. Document exactly which actions remain available during work. No unbounded task queue is needed.

## Work packages and review boundaries

### 4.1 Define explicit tab, interaction, and operation state

1. Replace independently mutable flags and parallel lists with typed state that distinguishes no dataset, ready, loading, processing/exporting, and closing. Keep the last committed dataset separate from a pending request. A recoverable failure returns to ready or no dataset; it is not a successful load.
2. Give each accepted operation an identity and immutable inputs, including its experiment, tab, dataset revision, selections, settings, and output destinations. A result can update the UI only if it still belongs to the active request/revision.
3. Commit a loaded dataset, its axis, title, image, and empty selection/derived state together after validation. Failed or canceled replacement leaves the last committed dataset usable. A first-load failure leaves a clear empty state.
4. Derive enabled menu actions and buttons from that state. Guard handlers too, because keyboard shortcuts and queued signals can bypass disabled buttons. Avoid assuming a crosshair or image exists before a load.
5. Define one LEEM interaction mode at a time: hover/click, rectangle, or line. Cancel an unfinished two-click selection when leaving its mode or replacing data. Keep signal connections stable or disconnect only the specific owned slot.
6. Make selection records own their overlay and curve identity. Removing a beam removes or invalidates its associated background and average results; changing a setting invalidates only the results that depend on it.

**Review boundary:** state and interaction changes with targeted transition tests; numerical corrections remain in separately identified Phase 3 changes. Keep mechanical renames separate.

**Evidence:** `docs/modernization/desktop-state.md` records state transitions, permitted concurrent actions, invalidation rules, and the chosen failed-load behavior. Tests cover ready → loading → success/error/cancel and stale completion after replacement.

### 4.2 Make background jobs observable and owned

1. Replace the stringly parameter dictionary at the UI boundary with typed load/export/analysis requests. Reuse Phase 3 services; do not move Qt widgets or plotting calls into workers.
2. Distinguish result, failure, cancellation, progress, and lifecycle completion. A request produces exactly one terminal outcome. The thread's finished signal is for cleanup, never proof of a successful read/write.
3. Catch failures at the job boundary, retain a diagnostic traceback, and deliver a concise operation-specific error to the UI. Include the affected filename or invalid field when known, with an action such as correcting the configuration or choosing another destination.
4. Retain workers until they finish; remove references and disconnect result callbacks during cleanup. Ensure widget access happens on the GUI thread and completed jobs cannot mutate a closed viewer.
5. Add cooperative cancellation at practical reader/batch boundaries. A long indivisible library call may finish before cancellation takes effect; discard its result and explain the pending state. Do not use forced thread termination as normal control flow.
6. Show measured progress when total work is known and an indeterminate busy state otherwise. On cancellation, success, or failure, reset progress and restore the correct controls.
7. Handle close while work is running: request cancellation, stop accepting new jobs, finish safe cleanup, and close only after workers and files are released. Implement waiting without freezing the event loop indefinitely.

**Review boundary:** worker protocol and lifecycle first, then progress/cancellation UI. Each change includes failure and cleanup tests, not only a successful operation.

**Evidence:** injected worker errors, canceled loads, delayed stale results, close during load/export, and repeated jobs demonstrate correct terminal outcomes and zero retained running jobs after cleanup.

### 4.3 Make images, selections, and plots agree

1. Centralize conversion from scene/image positions to the Phase 3 pixel convention. Reject points outside the image before integer indexing. Clicks use their own event position, independent of the last hover location.
2. Attach overlays in the image's coordinate system or apply a tested mapping so rectangles, lines, and markers continue to mark the same pixels under pan, zoom, window resize, and display scaling. Use the same bounds policy for selected beam and automatic background regions.
3. Fix navigation across the full valid interval `0 <= index < frame_count`, including a single-frame dataset. Update the image and frame label from one committed index.
4. Use shared scientific curve results for hover, clicked curves, rectangles, lines, beams, backgrounds, and averages. Preserve the distinct spatial axis of a line profile. Use time axes only for workflows retained by Phase 1.
5. Rebuild plots deterministically from current selections so repeated extraction does not accidentally duplicate curves. Preserve color/selection associations when clearing or undoing selections.
6. Remove raw-dtype storage for transformed floating-point curves. Key caches by dataset revision and all relevant settings, or remove the cache if measurement does not justify it. Never mutate source intensities while smoothing or normalizing.
7. Align labels with actual results: energy versus time versus line position; intensity versus normalized intensity. A toggle must update both the data interpretation and labels. Preserve any deliberate difference between displayed and exported transformation settings explicitly rather than silently forcing equivalence.
8. Validate smoothing/window controls through the shared validation rules. Invalid edits leave the last valid setting in effect and show a useful message; no unhandled conversion exception should escape a user action.

**Review boundary:** coordinate/navigation fixes, selection lifetime, and plot/cache integration are independently reviewable. Every scientific output change links to its Phase 3 regression case and change note.

**Evidence:** coordinate and workflow matrix below compares actual plotted arrays and selection coordinates with independently checked fixtures, alongside a small manual visual check.

### 4.4 Make exports and diagnostics trustworthy

1. Normalize the selected Qt binding's file-dialog responses in one adapter. Canceling either dialog must leave state and the filesystem untouched. Test a string directory result and the binding's file-selection return shape.
2. Snapshot the requested curves and settings at export initiation. Call Phase 3 extraction/serialization; use the correct axis and declared units. A later selection or smoothing change cannot alter a running export.
3. Define filename suffixes and collision handling for single, averaged, and beam/background batches. Preserve existing useful naming compatibility; require an explicit overwrite decision before replacing an existing user file.
4. Write each output through a temporary file in the destination directory and publish it only after a complete successful write. Clean failed temporary files. For a batch, report exactly which files succeeded, failed, or were canceled; do not claim whole-batch success when only part completed.
5. Bound parallel file work. Keep the dataset and application usable after permission errors, missing destinations, simulated short writes, or user cancellation. Do not silently substitute another destination.
6. Show success only from confirmed result events and include the resulting paths. Errors must remain visible in a GUI launch with no terminal; diagnostic detail must be available without replacing the user-facing explanation with a traceback.
7. Restore prior stdout/stderr targets when the console is disposed, disconnect its signals, and avoid unbounded message growth during repeated jobs. Route generated diagnostics to a user-selected or documented writable location, preserving the existing ability to inspect environment information.

**Review boundary:** exports and file safety separately from logging/console cleanup. No new numerical export modes are required by this phase.

**Evidence:** parse exported files back and compare axes/values with Phase 3 results; failure injection proves no truncated final file or false success, and existing destination contents survive a rejected overwrite.

### 4.5 Measure responsiveness and finish GUI consolidation

1. Measure the same workloads and machine conditions used at entry. Remove the fixed splash sleep and show actual initialization status only where startup work warrants it.
2. Use a GUI timer heartbeat to measure responsiveness while loading, analyzing, exporting, and canceling. Optimize or move work off the UI thread only where measurements show a budget failure; small hover extraction may remain synchronous if it meets the agreed budget.
3. During rapid mouse motion, ensure obsolete hover work cannot build an unbounded queue. The final displayed curve must match the last valid position. Any throttling must retain useful live hover behavior.
4. Run repeated load/clear/mode-switch/export cycles and inspect worker counts, overlays, signal-driven duplicate actions, open files, and memory. Confirm resources return to the documented steady state after cleanup.
5. Type the remaining maintained UI boundaries and remove temporary migration exceptions whose replacements are complete. Retain an exception only with its precise scope, reason, and follow-up decision; no blanket application exclusion may hide untyped first-party code.
6. Run the focused suite in CI and native manual sessions on Linux and Windows. Coordinate Apple Silicon automated checks and hands-on testing with Phase 5; an offscreen pass does not establish native focus, menus, or scaling behavior.
7. Update [AGENTS.md](../../../AGENTS.md) with verified GUI test commands, the selected binding/display prerequisites, routine versus slow/manual checks, and links to the desktop validation procedure. Revise its commands and scope notes as migration exceptions are removed.

**Review boundary:** measured performance changes separately from formatting and final type/lint cleanup. Record before/after measurements, not subjective claims that the application feels faster.

## Verification matrix

Use small deterministic synthetic fixtures in routine tests and selected repository data for manual/performance sessions. The example oracle `A[y, x, k] = 100*k + 10*y + x`, shape `(3, 5, 4)`, distinguishes axes, corners, and frames. Its pixel `(x=4, y=2)` has curve `[24, 124, 224, 324]`. Use a larger non-square fixture for LEED beam/background geometry so the current minimum selection size is meaningful. Phase 1/3 define exact region, smoothing, and normalization expectations.

| ID | Scenario and mechanism | Required observable outcome |
| --- | --- | --- |
| GUI-01 | Load valid LEEM/LEED data through the real window, then replace with a differently shaped dataset. | Correct tab, shape, first image, axis, units, and title; old overlays/curves/caches disappear only on successful replacement. |
| GUI-02 | After a valid load, attempt invalid YAML, empty directory, malformed image/undersized raw payload, and axis/frame mismatch; then load valid data. | Clear error with useful context, last committed dataset remains coherent, retry succeeds without restart; no false success event. Raw corruption checks respect Phase 3's documented header-inference limits. |
| GUI-03 | Delay load A, request load B or cancel A, then deliver A's result. | The documented conflict policy is enforced; stale A never overwrites B or changes another tab's experiment metadata. |
| GUI-04 | Cancel file dialogs, cancel work before/after an intermediate progress event, and close during load/export. | No canceled dialog writes; exactly one terminal outcome per accepted job; no partial dataset published, live worker abandoned, or late widget access. |
| GUI-05 | Navigate every frame, repeatedly press at both ends, and load a one-frame dataset. | Final frame really displays; image values, index, title, and units agree; indices stay in range. |
| GUI-06 | Hover/click all corners and an interior pixel of the oracle; click without prior hover; try negative and exact outer-boundary coordinates. Repeat after pan/zoom/resize. | Correct pixel curve and marker for valid input; invalid coordinates create no selection; transforms do not change the chosen data pixel. |
| GUI-07 | Create rectangles in each click direction and line profiles in both directions; switch modes after the first click; clear, disable, and re-enable modes. | Only the current mode consumes events; no orphan overlay or duplicate callback; completed selections match Phase 3 bounds/line oracles. |
| GUI-08 | Select multiple LEED beams, generate backgrounds twice, extract repeatedly, average, undo, and clear. Include near-edge beams. | Stable beam/color association, one intended curve per result, background bounds policy enforced, and dependent average/background state is invalidated consistently. |
| GUI-09 | Toggle smoothing/normalization in different orders, change windows, revisit a pixel, and reload. Include zero-valued and short curves. | Values match the selected scientific policy and never depend on stale cache order; source data is unchanged; labels describe the displayed quantity. |
| GUI-10 | For each retained I(t) workflow, exercise hover/selection/extraction/export and switch I(t) → I(V) → I(t). | Correct axis values and units throughout; unsupported historical time-series paths have the Phase 1 disposition rather than an accidental support claim. |
| GUI-11 | Export raw/smoothed selections, LEED averages and beam/background batches; mutate selections after export begins. | Correct number/names of files, each curve uses its snapshotted data/settings and correct axis; parsed values match Phase 3 expected output within its tolerances. |
| GUI-12 | Export to paths with spaces/non-ASCII characters; reject overwrite; inject permission/short-write failures. | Correct destination, existing files preserved unless overwrite was accepted, no incomplete final file, and accurate per-file success/error reporting. |
| GUI-13 | Enter empty, non-numeric, zero, negative, odd, and oversized smoothing/selection settings before and after loading. | Defined validation/correction messages; prior valid state remains intact; no unhandled event-handler exception. |
| GUI-14 | Run at least 20 load/clear/mode/export cycles with event-driven cleanup checks; close secondary plot windows. | Zero running jobs after cleanup, expected overlay/connection counts, released files, no accumulating duplicate callbacks, and memory within the measured steady-state allowance. |
| GUI-15 | Measure startup and representative operations under the agreed performance protocol; move the mouse rapidly during work. | All recorded budgets pass; controls/progress remain usable; final hover position is accurate and queued work stays bounded. |
| GUI-16 | Native manual session: menus, keyboard navigation, file dialogs, resize/scaling, secondary plots, console, shutdown; include macOS focus when available. | Documented workflow completes with readable UI and correct focus; native-only failures remain explicit release blockers for the affected support claim. |

Automated tests should exercise real handlers and inspect plot/selection data, not rely solely on screenshots. Use controlled worker signals and file-error injection for race/failure cases. Wait on observable signals/state with bounded timeouts rather than fixed sleeps. Keep a small number of real worker + filesystem integration tests so mocked results cannot hide broken wiring.

Proposed test location is `tests/gui/`, marked `gui`, coordinated with Phase 2's final package/test layout. Once those tests and configuration exist, run `uv run --locked pytest -m 'gui and not slow'` in the configured Qt environment and `uv run --locked pytest -m 'not gui and not slow'` for routine scientific regressions. Run the separately recorded slow/performance cases for this phase's acceptance. Also run the agreed `uv run --locked ruff check .`, `uv run --locked ruff format --check .`, and `uv run --locked ty check`. These are implementation acceptance commands, not commands claimed to pass in the current legacy checkout. Record the actual CI display setup and selected binding in the evidence.

## Completion gate and handoff

- [ ] Every Phase 1 supported desktop workflow is mapped to automated evidence or an explicitly documented manual check; no useful workflow disappears through consolidation.
- [ ] GUI-01 through GUI-15 pass for their applicable retained workflows; any inapplicable case links to the Phase 1 scope decision. Results include the tested commit, command, fixture, and expected/actual outcome.
- [ ] Load and export success are distinct from thread completion; failure/cancel/stale-result/shutdown cases leave consistent state with no retained active jobs.
- [ ] Coordinates, final-frame navigation, plot labels, transformation settings, and supported exports agree with Phase 3 scientific results; intentional corrections link to change notes.
- [ ] `docs/modernization/desktop-performance.md` contains numeric budgets agreed before acceptance, reproducible before/after measurements, and passing results. Undecided budgets cannot be marked passed.
- [ ] `docs/modernization/desktop-validation.md` contains the completed matrix, Linux/Windows manual records, remaining platform limits, and Apple Silicon automated/hands-on status. Unavailable macOS hardware remains an explicit Phase 5 release-validation dependency.
- [ ] The maintained application passes its configured scientific/GUI, lint, formatting, and type checks. Temporary migration exclusions are removed or individually justified with a recorded disposition.
- [ ] Phase 5 receives the state model, validation/performance evidence, diagnostic destination policy, native platform limitations, and an accurate description of user-visible fixes for documentation and release acceptance.
- [ ] `AGENTS.md` provides reproducible GUI test setup/commands and distinguishes automated checks from native manual acceptance; its instructions agree with the configured CI display environment.

Do not close the phase solely because the happy-path demonstration works. A known failure that corrupts analysis state, silently changes the selected pixels/results, loses output, or claims success on error blocks the completion gate. Missing native validation constrains the platform release claim and must remain visible in Phase 5.
