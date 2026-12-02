# PLEASE modernization plan

Status: planning draft. Updated: 2026-12-02.

## Purpose and outcome

Modernize PLEASE into a reproducible, maintainable Python desktop application with trustworthy scientific behavior, meaningful tests, type hints, current dependencies, and usable documentation. This is a bounded modernization of the existing application. New feature development is outside this plan's scope.

## Confirmed scope

- Target the latest stable Python release and current stable versions of retained dependencies; remove or replace obsolete dependencies when necessary.
- Adopt `uv`, Ruff, `ty`, pytest, modern package metadata, and a reproducible dependency lockfile.
- Preserve useful LEEM and LEED workflows, including hover-driven LEEM curves, selections, region extraction, existing time-series behavior where valid, smoothing, and numerical exports.
- Maintain existing input formats and experiment configuration compatibility, with explicit validation and documented corrections.
- Add scientific unit tests, file and workflow integration tests, focused GUI checks, and installation verification.
- Provide current user, scientific-method, installation, and contributor documentation.
- Develop through small PRs into a long-running branch created from clean `master`.

Correctness and usability fixes needed for existing workflows remain in scope; new features do not.

## Starting evidence

The inspected baseline is local `master` at `aaea79bcf05beea5f60a3a160f2f653476d833ac`. Static inspection found an older GUI alongside an unfinished package refactor, some existing tests and CI, PyQt5 imports alongside PyQt6 dependency declarations, a documented 16-bit image precision problem, and suspected region-averaging defects. The application and tests have not yet been run during planning.

The [legacy image tests](/home/mgrady/repos/personal/PLEASE/source/tests.py:98) document the precision problem. The [GUI entry point](/home/mgrady/repos/personal/PLEASE/source/main.py:18) and [project metadata](/home/mgrady/repos/personal/PLEASE/pyproject.toml:8) show the Qt binding mismatch. Recheck [Python releases](https://www.python.org/downloads/), [PyQtGraph requirements](https://pyqtgraph.readthedocs.io/en/latest/getting_started/installation.html), and Qt binding compatibility when implementation begins; this plan does not freeze dependency versions.

## Platforms and distribution

| Target | Planned support |
| --- | --- |
| Linux x86_64 | Primary development and release platform; native CI and installation checks |
| Windows x86_64 | Primary release platform; native CI and installation checks |
| macOS Apple Silicon | Native ARM64 Python dependency installation and automated tests; hands-on application and packaging validation requires a tester or temporary hardware access |

Platform work focuses on Python environment compatibility and application packaging. Validate that the selected Python, scientific libraries, Qt binding, and plotting library install and run together on Apple Silicon. Native ARM64 macOS CI is available without the owner having a Mac; see [GitHub's runner documentation](https://docs.github.com/en/actions/reference/runners/github-hosted-runners). Successful dependency installation does not establish desktop usability. Minimum OS versions, Linux distribution coverage, and final installer formats remain open decisions.

Start with one `pyproject.toml` and one universal `uv.lock` across the supported platforms. A separate Apple Silicon dependency list should normally be unnecessary; add platform-specific dependency markers only where compatibility testing demonstrates a need. Lockfile resolution alone does not prove that dependencies install or run on ARM64, so verify installation, application startup, representative analyses, and any packaged distribution on that platform. See [uv lockfiles](https://docs.astral.sh/uv/concepts/projects/layout/#the-lockfile) and [platform-specific dependencies](https://docs.astral.sh/uv/concepts/projects/dependencies/#platform-specific-dependencies).

## Development workflow

Use `codex/modernize-python` as the long-running integration branch, starting from the verified `master` baseline above. The modernization plan is the first commit on that branch. Begin implementation with a clean working tree, preserving any unrelated work without discarding changes.

Create short-lived topic branches from that integration branch. Their PRs target `codex/modernize-python`, and CI must validate that target rather than only PRs to `master`. Keep mechanical cleanup, structural refactoring, dependency upgrades, and scientific corrections separately reviewable. Every PR should explain its behavior change and relevant validation.

Update contributor instructions to describe this workflow. Remote publication and PR creation are later execution steps requiring authorization; this plan does not publish anything. Merge the integration branch into `master` deliberately after release acceptance, rather than merging unfinished phases individually into `master`.

## Phased delivery

### Detailed phase plans

The following files expand this roadmap into implementation work packages, repository evidence, verification cases, and completion checklists. They are plans, not records of completed modernization. The deeper inspection was performed on `codex/modernize-python` at `3857750`, whose application code is unchanged from the baseline above.

| Phase | Detailed plan | Main handoff |
| --- | --- | --- |
| 1 | [Establish behavior and scientific expectations](modernization/phase-1-behavior-and-scientific-expectations.md) | Workflow inventory, portable reference fixtures, scientific contracts, and defect reproductions |
| 2 | [Modernize runtime and tooling](modernization/phase-2-runtime-and-tooling.md) | Reproducible environment, installed GUI entry point, compatibility evidence, and CI |
| 3 | [Consolidate typed scientific modules](modernization/phase-3-typed-scientific-modules.md) | Verified readers, configuration, extraction, transformations, and exports used by the GUI |
| 4 | [Restore desktop reliability](modernization/phase-4-desktop-reliability.md) | Consistent application state, recoverable background work, GUI acceptance, and measured responsiveness |
| 5 | [Package, document, and release](modernization/phase-5-package-document-and-release.md) | Tested release artifacts, worked examples, accurate support claims, and release acceptance |

Execute the phase gates in order. Investigation, fixture design, documentation, and packaging experiments can overlap where they do not depend on unresolved semantics. Phase 2 delivers basic packaging and startup; Phase 5 verifies the final distribution. Phase 1 defines scientific contracts; Phase 3 implements and verifies the calculations; Phase 4 verifies their use through the desktop. Failures discovered downstream return to the owning phase with regression evidence.

Use these evidence rules for every phase:

- Mark observations as static inspection, independently calculated expectation, executed result, or proposed behavior. Historical output cannot serve as the oracle for a known defect.
- Record source revision, environment, input/fixture identity, command or manual steps, expected versus actual result, and reviewer/date for each completion gate. Proposed execution records live under `docs/modernization/`; tests and fixtures remain executable repository assets.
- Keep gates open when evidence is missing or a required platform/test is skipped. A documented blocker explains incompleteness; it does not convert it into acceptance. Any changed scope or supported behavior must be an explicit decision.
- Treat paths, test names, and commands for future modules as proposed until their owning phase creates them. Each phase must leave a reproducible verification procedure for its successor.
- Maintain [AGENTS.md](../../AGENTS.md) in the same change that introduces or changes working setup, startup, test, lint, format, type-check, or build commands. Each phase verifies that its current commands, prerequisites, and relevant code-layout guidance agree with CI and contributor documentation; keep unimplemented commands in these plans.
- Preserve reviewable PR boundaries between mechanical moves, runtime changes, scientific corrections, and GUI behavior. All temporary migration exceptions need a reason, an owner, and a removal point.

### Phase 1 Establish behavior and scientific expectations

Inventory implemented workflows and distinguish them from documented intentions, unfinished work, and known defects. Attempt an isolated runnable historical baseline; if startup is blocked, record the blocker and characterize independently callable readers and numerical routines while preparing the smallest runtime repair.

Define pixel orientation, frame order, units, region inclusion, sum versus mean intensity, smoothing, normalization, time axes, and export semantics. Retain useful existing tests and introduce small synthetic examples with independently calculated answers. Establish portable access to selected repository samples.

**Completion gate:** A reviewed workflow inventory, executable initial regression checks, explicit known defects, and a documented scientific compatibility policy.

### Phase 2 Modernize runtime and tooling

Move from Poetry to `uv` and standard project metadata. Resolve current dependencies on the target Python release, select one Qt6 binding, and retain the existing plotting approach where practical. Consolidate packaging and application startup so installation exercises the real GUI rather than only the partial package.

Introduce Ruff formatting/linting, `ty`, pytest, and CI. Apply checks incrementally to legacy code with explicit temporary exceptions; migrated modules must pass their checks. Keep broad formatting changes separate from behavior changes.

**Completion gate:** A clean checkout installs reproducibly, launches the application, and completes representative LEEM and LEED import → extraction → export workflows. Dependency or platform blockers have explicit resolutions.

### Phase 3 Consolidate typed scientific modules

Extract file reading, validated experiment configuration, curve extraction, and transformations from GUI event handlers into modules with small, testable interfaces. Reuse sound portions of the unfinished refactor and retire duplicate paths as replacements become verified.

Add type hints, explicit array dtype/shape conventions, structured errors, and tests independent of Qt. Reproduce suspected numerical defects before fixing them. Document intentional output changes separately from structural refactoring.

**Completion gate:** Core scientific operations pass independent numerical tests, migrated paths pass type/lint checks, and the GUI uses the verified implementations.

### Phase 4 Restore desktop reliability

Make loading and calculation failures visible and recoverable. Improve background work, progress, cancellation, resource handling, and responsiveness as required by existing workflows. Align plotting and export behavior, and verify image-to-pixel coordinates under relevant display transformations.

Exercise user-visible workflows with focused GUI integration checks and representative manual sessions. Remove temporary migration exceptions as the remaining application code becomes typed and consolidated.

**Completion gate:** Existing supported workflows are reliable, failed operations leave consistent state, and the maintained application passes its agreed checks.

### Phase 5 Package document and release

Provide an application entry point, bundled resources, and installable distributions for the agreed platforms. Write a quick start, worked LEEM/LEED examples, supported-format guidance, numerical-method notes, contributor instructions, and a changelog explaining corrected behavior.

Validate installations on clean environments and arrange hands-on macOS checks before claiming equivalent release validation. Review the release candidate before the eventual integration into `master`.

**Completion gate:** A new user can install and complete documented analyses; release artifacts, support limits, and scientific changes are documented.

## Validation and reference data

Use complementary evidence: synthetic fixtures with known values, existing repository datasets, recovered historical files if available, and suitable public data. Development can proceed without recovering additional graduate-school data. Inspect public datasets for relevant formats, provenance, and reuse terms before incorporating them.

Prioritize tests for bit-depth preservation, non-square image orientation, frame/axis correspondence, region boundaries, averaging, smoothing edges, malformed configuration, and exported values. Historical output alone cannot validate a known bug. Use small fixtures in routine CI and selected larger datasets for integration and performance checks.

Maintain versioned fixture descriptions, provenance, and independently checked expected results. Keep small fixtures convenient for routine CI and document how to obtain any larger reference datasets.

## Open decisions and risks

| Decision or risk | Resolution point |
| --- | --- |
| Corrected scientific behavior versus reproducing historical results | Owner approved corrected defaults with before/after release notes on 2026-12-02; see the scientific contract. Any compatibility mode requires a concrete use case. Phase 1 implements no scientific corrections. |
| Qt binding and latest-Python dependency support | Phase 2 compatibility evaluation; replace blockers rather than silently weakening the target. |
| Representative data, tolerances, hardware, and performance budgets | Establish during baseline work; measure before setting release thresholds. |
| Minimum OS versions and installer choices | Resolve before distribution work; test Python installation and packaged distributions on each claimed target. |
| Apple Silicon hands-on access | Identify a tester or temporary access before final macOS release validation. |

## Definition of done

The modernization is complete when the maintained application installs reproducibly on its declared platforms, completes its supported workflows, passes scientific and desktop validation, has meaningful type coverage and current documentation, and records intentional numerical changes. All temporary migration exceptions must be removed or explicitly justified.

After release, PLEASE enters maintenance for defects and dependency compatibility. New feature development remains outside this plan's scope. Record research findings with source links and brief summaries as modernization proceeds.
