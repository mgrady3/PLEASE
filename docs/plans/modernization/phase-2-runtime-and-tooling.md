# Phase 2: Modernize runtime and tooling

Status: implementation plan; no phase acceptance claimed. Updated: 2026-12-02.

Parent: [PLEASE modernization plan](../modernization.md). Previous: [Phase 1](phase-1-behavior-and-scientific-expectations.md). Next: [Phase 3](phase-3-typed-scientific-modules.md).

## Outcome and boundaries

A clean checkout on each target platform installs the real desktop application with one reproducible dependency definition. A single Qt6 binding, a packaged application entry point, and a working check suite replace the disconnected legacy launch and partial package installation.

This phase owns packaging foundations, compatibility repairs, initial developer tooling, and CI. It does not redesign scientific algorithms, complete the typed scientific extraction, or deliver the final desktop installers. Preserve the Phase 1 compatibility ledger while changing the runtime; any necessary numerical change must have its own regression evidence and separately reviewable change.

## Evidence from the repository

These are static findings from the application baseline `aaea79bcf05beea5f60a3a160f2f653476d833ac`, inspected on `codex/modernize-python` at `3857750`. They are not claims of successful installation or execution.

| Evidence | Consequence for this phase |
| --- | --- |
| [pyproject.toml](../../../pyproject.toml) uses Poetry, Python `>=3.7,<3.10`, and PyQt6; [source/main.py](../../../source/main.py), [source/please.py](../../../source/please.py), and several helpers import PyQt5. | Dependency resolution and actual GUI imports describe different applications. Select and migrate one binding throughout the maintained import graph. |
| `source/main.py` imports `MainWindow` from `please`, relying on `source/please.py` being found first; the root [please package](../../../please/__init__.py) and [please/ui](../../../please/ui/__init__.py) are empty. | A passing `import please` or package test is not proof that the GUI is installed. Eliminate this module/package name collision and script-directory dependence. |
| The legacy GUI uses unqualified helper imports such as `LEEMFUNCTIONS`, `qthreads`, and `experiment`; the unfinished package has independent `please.io` and `please.model` paths. | Move the working application into one package mechanically before consolidating algorithms in Phase 3. Do not assume the unfinished package can already replace it. |
| `MainWindow.setupMenu` creates `QtWidgets.QAction`; `Viewer.load_experiment` uses `QtGui.QFileDialog`; `main()` uses Qt5 enum forms and `exec_()`. | Review moved Qt classes, enum names, event-loop calls, signals, dialog return values, and plotting integration during the Qt6 migration. An import-only test will miss these paths. |
| [source/experiment.py](../../../source/experiment.py) calls `yaml.load(f)` without a loader. | Loading existing experiment YAML needs an explicit compatible loader; test the template and sample configurations before accepting the upgrade. |
| [source/main.py](../../../source/main.py) reads `Images/Splash-scaled.png` relative to the checkout and invokes `source/cmd.scpt` on macOS. | Package retained assets and investigate the historical focus workaround on the selected Qt6 stack. Do not require checkout files or a focus-stealing script to launch. |
| [CI](../../../.github/workflows/python-package.yml) runs Ubuntu, Python 3.7–3.9, Poetry, flake8, and unittest; triggers target only `master`. [tox.ini](../../../tox.ini) excludes `source`, `Tests`, and `TestData` from flake8. | New CI must cover the integration branch and real application code, not only the partial refactor. |
| Package tests use `pkg_resources` for fixtures; [source/tests.py](../../../source/tests.py) has a known expected failure and writes temporary data beside source files. [Tests](../../../Tests) contains interactive demos. | Preserve useful assertions while making collection, resources, temporary directories, and manual-demo boundaries explicit. |
| SciPy is declared but has no import in the inspected Python files. Pendulum is used for a date string in [configinfo.py](../../../source/configinfo.py). Traits powers only the unfinished [model interfaces](../../../please/model/interfaces.py). | Audit dependency necessity rather than carrying the old list forward unquestioned. Removing Traits requires preserving or intentionally retiring its model behavior, not just deleting a dependency. |

## Entry conditions

- Phase 1 provides a workflow inventory, baseline attempt record, small fixtures, and a compatibility ledger distinguishing correct behavior from known defects.
- The baseline checks have exact collection commands and expected failures. A blocked historical GUI is allowed as an input only with its blocker recorded and independently testable scientific cases available.
- Confirm the existing integration branch and clean worktree; topic branches target `codex/modernize-python`. Do not recreate the integration branch or reset unrelated work.
- Record the implementation date and recheck the latest stable Python and retained dependencies then. This plan deliberately does not freeze version numbers or assume that package wheels exist for every target.

## Proposed package shape

Use the following as an implementation starting point, with any adjustment recorded before dependent work:

```text
src/please/
    __init__.py          # empty; importing the package does not start Qt
    __main__.py          # python -m please
    app.py               # application creation and main()
    ui/                  # migrated MainWindow, Viewer, dialogs, console, workers
    legacy/              # temporary helpers awaiting verified Phase 3 replacements
    io/                  # existing readers retained until verified consolidation
    model/               # retained model behavior, pending Phase 3 decisions
    resources/           # retained runtime assets
tests/
    ...                 # collected scientific, workflow, GUI, installation checks
```

The GUI launcher `please` and `python -m please` must call the same `main()` implementation. Existing scientific package imports should either remain valid or have a documented migration disposition. A temporary `source/main.py` forwarding shim may preserve the documented source launch command; it must call the installed package without modifying `sys.path` or maintaining a second application.

## Work packages and review boundaries

### 2.1 Record the compatibility and dependency decision

1. Inventory runtime imports, development-only tools, resources, and platform hooks. Include helpers imported indirectly by `WorkerThread`, not just imports from `main.py`.
2. Create `docs/modernization/runtime-compatibility.md` with an exact candidate Python/Qt/pyqtgraph/scientific stack and a result for Linux x86_64, Windows x86_64, and native macOS ARM64. For each record interpreter architecture, OS, resolved versions, install result, import result, and GUI startup result separately.
3. Evaluate PyQt6 first because it is already declared, but select it only after the stack works together. If another Qt6 binding resolves a blocker, record why, migrate signals and binding-specific APIs consistently, and install only the selected binding.
4. Classify each old dependency: retain NumPy/Pillow/PyYAML/pyqtgraph and the selected Qt binding where used; remove SciPy if the audit confirms it is unused; replace the simple Pendulum date use with the standard library if that preserves behavior. Retain Traits temporarily until its tested model behavior is migrated or its removal is explicitly justified.
5. Keep IPython/Jupyter/notebook optional for developer use if there is a real workflow requiring them; they are not required to launch or test the application. Replace the existing isort/flake8 workflow with Ruff.
6. For a latest-Python blocker, document the failing dependency and attempt upgrade, replacement, or a bounded source/API change. Do not silently choose an older interpreter and mark the target met. An unresolved mandatory-platform dependency blocker keeps this gate open.

**Deliverable:** compatibility decision and dependency disposition table, including evidence links and remaining risks. Dependency changes are independently reviewable from code moves and formatting.

### 2.2 Establish uv project metadata and locking

1. Convert package identity, description, authorship, license, readme, Python support, and dependencies to standard `[project]` metadata. Reconcile the existing metadata version `2.0.0` with GUI/documentation `1.0.0`; use one source for the development version without implying a release has occurred.
2. Configure a build backend for the actual `src/please` package and resources. Evaluate `uv_build` first; record a concrete requirement before selecting a more complex backend.
3. Manage dependency additions/removals through `uv add`/`uv remove`; use dependency groups for tests and lint/type tools. Make the default `dev` group include the `test` group so the verification commands below retain their test tools. Keep runtime installation separate from optional developer conveniences.
4. Commit `.python-version`, `pyproject.toml`, and one universal `uv.lock`. Set `requires-python` and tool target versions to the supported interpreter policy actually tested. Use platform markers only for demonstrated differences.
5. Pin or constrain the selected build backend and record the uv version used by CI. Runtime lock reproducibility does not by itself pin isolated build requirements.
6. Replace Poetry commands in active development instructions and CI. Remove `poetry.lock` only when the uv path is verified; retain historical environment evidence in the Phase 1 record rather than leaving two active lockfiles.
7. Add ignore rules for generated environments and tool caches. Do not delete or overwrite a developer's existing environments to perform the migration.

**Verification:** a new environment syncs from the committed lock without editing it; an intentionally stale manifest/lock pair fails the locked check. Runtime-only installation contains all GUI requirements without needing notebooks or test packages.

### 2.3 Package the working application and repair runtime compatibility

1. Move legacy application files into the proposed package, following `AGENTS.md`: relative imports may stay within a sub-package; cross-package imports are absolute and refer to the defining module rather than re-exports. Preserve algorithms and state transitions during the move. Re-run characterization checks before making binding/API changes.
2. Implement the shared module and GUI entry points; importing `please` must not create windows, redirect stdout, or start an event loop. Keep application construction separable enough for a bounded startup/close test.
3. Migrate every maintained Qt import, including helpers such as `LEEMFUNCTIONS.getRectCorners`, colors, YAML output, terminal, and worker code. Audit Qt enums, moved classes, dialog APIs, signal signatures, integer geometry arguments, and pyqtgraph image/plot options against the selected versions.
4. Update YAML loading through an explicit safe loader while preserving valid historical scalar/configuration forms. Add a regression for the compatibility repair; defer the full validated configuration model to Phase 3.
5. Load retained resources through package resource APIs. Verify the splash asset from a built installation, not only a source checkout. Investigate and disposition the old macOS AppleScript hook; a startup workaround must not silently require inaccessible checkout files.
6. Remove obsolete imports and API use only as evidenced by failures or the dependency audit. Avoid numerical changes in a general compatibility PR. Necessary fixes affecting values get their own fixture and compatibility-ledger entry.

**Deliverable:** the installed application opens both LEEM and LEED views and can run the selected representative workflows. Phase 4 owns comprehensive lifecycle/error handling and removal of the artificial splash delay; Phase 5 owns final installer formats and release acceptance.

### 2.4 Make existing tests discoverable and meaningful

1. Port or explicitly collect useful `unittest.TestCase` tests with pytest; rewriting every assertion is unnecessary. Establish a collection manifest so moving tests cannot silently drop cases.
2. Replace `pkg_resources` fixture lookup with `importlib.resources` or pytest fixtures, according to whether the data belongs in the package. Move generated data to per-test temporary directories.
3. Keep `Tests/testmouse.py` and `Tests/testsplash.py` as documented manual demos or convert their useful assertions into GUI tests. Exclude interactive demos explicitly rather than accidentally running them during test discovery.
4. Make known scientific defects strict expected failures with a defect identifier and removal phase. Preserve the 16-bit precision defect as a failing expectation until Phase 3 fixes it; do not pass it by weakening assertions or using low-valued data that hides truncation.
5. Register markers for `gui`, `integration`, and `slow`. Keep small numerical fixtures in the default run; gate expensive repository-dataset checks explicitly. A default run must collect nonzero scientific and workflow tests.
6. Add bounded tests for application construction, import identity, resource lookup, and one LEEM and one LEED import → extraction → export path using Phase 1 fixtures. Establish `tests/gui` with the registered `gui` marker and a signal-driven Qt harness; evaluate `pytest-qt` against the selected binding before adopting it. Use observable completion signals or bounded waits, never an indefinitely running event loop.

**Deliverable:** a collection summary mapping prior tests to retained/replaced/retired cases, plus test markers and fixture instructions. No global “ignore all failures” mechanism.

### 2.5 Introduce checks without hiding the application

1. Configure Ruff formatting and a small initial lint ruleset covering real errors and imports; preserve the repository's documented 120-character preference unless a separate style decision changes it. Apply formatting in a dedicated mechanical PR.
2. Configure `ty` for the selected interpreter and checked source roots. Require new startup/resource adapters and migrated modules to have annotated public inputs/outputs and pass their checks.
3. Inventory pre-existing findings before setting exceptions. Create `docs/modernization/tooling-exceptions.md` with exact path/rule, reason, owner/work package, removal phase, and check proving removal. Start with explicit legacy-only scopes; do not permanently exclude all `source` or the new `ui` package.
4. Permit narrow third-party typing suppressions where bindings lack usable typing, with a local explanation. Do not disable unresolved imports globally or replace all arrays and Qt interfaces with unchecked `Any` to claim coverage.
5. Expand the enforced file set whenever code moves into maintained modules. Phase 3 removes scientific exceptions; Phase 4 closes remaining application exceptions or documents a specific durable third-party limitation.
6. Record checked modules and outstanding exceptions alongside CI results. Tool success with an empty or irrelevant checked set is a failure of this phase's gate.

**Verification:** seed one deliberate lint error and one wrong type in disposable copies of checked modules and confirm the checks fail; remove the mutations. Repeat collection inspection after moving code.

### 2.6 Replace CI and document the developer loop

1. Update the workflow to run on PRs to `codex/modernize-python` as well as `master`, and pushes to the relevant integration/release branches. Confirm actual workflow triggering during authorized remote execution; local YAML inspection alone cannot verify it.
2. Use current supported action versions and an explicitly selected uv version. Build native Linux x86_64, Windows x86_64, and macOS ARM64 jobs on the selected Python release; assert architecture rather than relying on a runner label's name.
3. In each job run locked installation, scientific tests, and bounded GUI startup/workflow checks with the selected Qt binding. Configure Linux display dependencies or offscreen Qt deliberately and record which mode was used.
4. Run Ruff and ty as required checks. Run package construction and a non-editable wheel installation smoke test outside the repository so editable imports cannot mask missing files. Ensure an sdist can rebuild the wheel.
5. Cache only as an optimization keyed to interpreter/platform/tool and lock state; retain a clean-install path. Upload failure logs and useful GUI diagnostics, with explicit timeouts and no indefinitely open application.
6. Update [CONTRIBUTING.md](../../../CONTRIBUTING.md), [AGENTS.md](../../../AGENTS.md), and the minimal install/start portions of [INSTALLATION.md](../../../INSTALLATION.md). Explain the integration branch, dependency updates, checks, markers, and temporary exceptions. Keep `AGENTS.md` concise: verified setup/startup, routine and targeted tests, lint, format-check and format-write commands, type checks, and build commands, including working directory and GUI prerequisites. Replace superseded baseline commands in the same PR and link to longer instructions. Full user tutorials remain Phase 5 work.

**Deliverable:** CI configuration and local commands exercising the same implementation. Remote execution evidence is recorded when publication is authorized; a plan or local run must not be reported as green hosted CI.

## Verification protocol

The commands below are the **proposed post-migration interface**, not commands already available or run during this planning pass. Finalize exact group names and paths in work packages 2.2–2.5. From the repository root:

```sh
uv lock --check
uv sync --locked --group dev --group test
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked ty check
uv run --locked pytest --collect-only -q
uv run --locked pytest -m "not slow"
uv build
uv run --locked python -m please
```

All noninteractive verification commands must exit successfully and show the intended source/test coverage; tests must finish within their configured timeouts. The final command is a manual startup check and is closed by the tester. CI uses the bounded GUI smoke test instead. Use `--locked` to detect manifest drift rather than `--frozen`, which skips that validation. [uv locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/)

| Check | Required result and retained evidence |
| --- | --- |
| Fresh environment on each target architecture | Locked runtime and test installs succeed; record OS, machine architecture, Python, uv, binding and resolved versions. No preinstalled undeclared package is needed. |
| Import identity | `please` resolves to the installed package; imports do not launch Qt. No bare legacy helper import depends on cwd or `PYTHONPATH`. |
| Module and GUI launcher | Both entry points reach the same main window; menus instantiate, file dialogs open, and closing exits cleanly. No second Qt binding is loaded. |
| LEEM representative | Load the agreed small raw/image fixture, navigate frames, obtain a hover curve and selected curve, and export. Verify frame count, axis values, selected pixel identity, and parsed export numbers against Phase 1 expectations. |
| LEED representative | Load the agreed fixture, select an interior beam region, extract and export. Compare coordinates, curve count, axis, and output values with the Phase 1 ledger. Known averaging defects remain explicitly identified pending Phase 3 rather than called scientifically correct. |
| Existing time series | Load the Phase 1 supported time-series case and confirm a seconds axis and exported frame correspondence survive runtime changes. Any pre-existing time-series defect stays explicitly recorded. |
| Configuration compatibility | Template and representative repository YAML load after relocating paths; canceling the open dialog does not crash. Invalid data produces a bounded failure rather than an indefinite startup/test hang. Full structured validation is Phase 3. |
| Built artifact | Build wheel and sdist, rebuild from the sdist, and install non-editably into a fresh environment outside the checkout. Launch with no checkout on the import path and verify retained resources. A successful editable install alone fails this check. |
| Regression accounting | Report collected/passed/failed/skipped/expected-failure counts and their changes. Every failure is fixed or tied to a pre-existing Phase 1 defect; new runtime failures block completion. |
| Tool enforcement | Checks cover the entrypoint, new adapters, and agreed migrated modules; intentionally invalid disposable examples are rejected. All excluded modules/rules appear in the exception register. |
| Hosted CI | Required jobs run on a PR targeting the integration branch, with platform/architecture evidence. If remote runs are unavailable, record this gate as pending rather than infer success. |

Package contents and build behavior are controlled by the selected backend, so inspect artifacts instead of assuming `uv build` includes everything. [uv building distributions](https://docs.astral.sh/uv/concepts/projects/build/) Configure interpreter selection and temporary module overrides using the installed ty version's supported settings. [ty configuration](https://docs.astral.sh/ty/reference/configuration/)

## Completion criteria

- [ ] `runtime-compatibility.md` records the latest-stable target decision, dependency dispositions, exact versions tested, and successful native installation/startup evidence for all three target architectures.
- [ ] One standard project definition and `uv.lock` replace the active Poetry workflow; stale-lock checks fail as intended and a clean locked sync leaves the manifest/lock unchanged.
- [ ] The selected Qt6 binding is used consistently throughout maintained code; no accidental PyQt5 import or second binding remains in the shipped import graph.
- [ ] The package contains the real GUI, required helpers and resources; module and GUI launchers work from outside a checkout after wheel installation, and an sdist rebuild succeeds.
- [ ] LEEM and LEED import → extraction → export workflows pass the recorded runtime expectations, including axis/value comparisons and disclosed known scientific defects. The supported time-series characterization also survives.
- [ ] Existing useful tests are accounted for, small fixtures run portably, and GUI smoke tests terminate. Every skip/expected failure has a specific reason and follow-up phase.
- [ ] Ruff, ty, and pytest are required checks over meaningful source/test scopes, with no newly introduced findings and a bounded exception register assigned to Phases 3–4.
- [ ] CI includes integration-branch PRs and all target architectures; actual hosted results are linked when authorized. Unresolved platform or dependency failures keep this phase incomplete.
- [ ] `AGENTS.md`, contributor instructions, and minimal installation instructions match the verified commands and CI. Both formatting checks and formatting edits are documented distinctly; evidence includes commit, platform, commands, results, and remaining limitations.

## Decisions and handoff

| Decision | Deadline and evidence |
| --- | --- |
| Latest stable Python, Qt6 binding, and retained versions | Before locking the runtime; official release/support references plus native compatibility results, rechecked at implementation time. |
| Final package layout and transitional launch shim | Before application moves; import map, outside-checkout smoke test, and a retirement owner for every shim. |
| Traits retention/replacement and unused dependencies | Audit in 2.1; removal follows preservation of tested behavior. Phase 3 receives any remaining model decision explicitly. |
| Format/lint/type scopes and exceptions | Before checks become required; preserve documented conventions and name exact exception expiry phases. |
| OS runner images and minimum OS support | Tested CI environments chosen here; final minimum desktop OS and installer claims are resolved in Phase 5. |

Hand Phase 3 a working installed application, tests, import map, numerical compatibility ledger, and tooling exception register. Hand Phase 4 the remaining Qt lifecycle/focus/splash work and desktop-specific typing gaps. Hand Phase 5 artifact/resource conventions, platform results, and any unverified hands-on macOS behaviors. Offscreen or automated ARM64 startup does not establish equivalent desktop usability.
