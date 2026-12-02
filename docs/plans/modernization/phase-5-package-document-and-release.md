# Phase 5: Package, document, and release

Status: implementation plan; no release acceptance claimed. Updated: 2026-12-02.

Parent: [PLEASE modernization plan](../modernization.md). Prerequisites: [Phase 2 runtime and tooling](phase-2-runtime-and-tooling.md), [Phase 3 scientific modules](phase-3-typed-scientific-modules.md), and [Phase 4 desktop reliability](phase-4-desktop-reliability.md).

## Outcome and scope

A new user can install an identified release artifact, load the documented LEEM and LEED examples, extract scientifically verified curves, and export the expected values without a developer checkout. Each advertised platform and installation method has its own evidence. The release explains intentional numerical changes and the limits of compatibility with historical results.

Phase 2 owns the first working package, application entry points, dependency lock, and basic installed-package checks. This phase finishes distribution contents, platform-specific delivery decisions, user documentation, clean-machine validation, and the release-candidate review. It does not add new scientific operations, new file formats, a replacement GUI, or an automatic update service.

Documentation drafting and distribution experiments may begin earlier. Final acceptance requires the completed scientific and desktop gates; packaging cannot waive their failures.

## Repository findings that drive the work

These are source/document observations at application baseline `aaea79b`, with the parent plan added at `3857750`; no installed release was exercised while drafting this file.

| Evidence | Consequence for this phase |
| --- | --- |
| [Project metadata](../../../pyproject.toml) says `2.0.0`; [README](../../../README.md), [release notes](../../../RELEASENOTES.md), and [GUI startup](../../../source/main.py) say `1.0.0`. | Choose the release version deliberately and make installed metadata, UI, artifacts, and current documentation agree. Neither old number establishes a shipped modernization release. |
| [Startup](../../../source/main.py) resolves `Images/Splash-scaled.png` relative to the source tree and invokes `cmd.scpt` on macOS. | Verify packaged resources and native macOS menu/focus behavior after Phases 2/4 remove or replace historical assumptions. |
| [Diagnostics](../../../source/configinfo.py) writes `config-info-output` beside source and assumes Conda-specific environment discovery. | Exercise the Phase 4 replacement from a read-only installation and a non-Conda environment. Runtime data must go to a documented writable destination. |
| [Installation instructions](../../../INSTALLATION.md) prescribe Python 2.7/3.5, Conda, PyQt5, and direct execution of `source/main.py`. | Replace the current installation path completely, while labeling any retained historical instructions as archival. |
| [Usage](../../../USAGE.md) describes external subtraction of exported LEED background curves; the README describes background subtraction more broadly. | Document only the background operations confirmed in Phase 1 and implemented by Phase 3, with extraction and subtraction clearly distinguished. |
| [Sample instructions](../../../TestData/Instructions.md) use [config_test_data.py](../../../TestData/config_test_data.py), which requires the `TestData` working directory and rewrites four tracked YAML files containing author-specific paths. | Supply a tested, portable example setup that writes local configuration copies without modifying checked-in data. |
| `TestData/` occupies about 420 MiB in this checkout; `Images/` about 37 MiB, including screenshots and artwork source. | Inspect distribution contents and include only selected runtime assets and small teaching fixtures. Larger scientific samples remain separately documented integration inputs. |
| [Contributor instructions](../../../CONTRIBUTING.md) describe branches from `master`, historical OS versions, and writing diagnostics to source. | Update contribution and support guidance to the integration branch, modern checks, and actual diagnostics behavior. |

## Inputs and decisions required

Before finalizing build recipes, record a distribution decision in proposed `docs/modernization/release-matrix.md` containing:

- Exact Python minor/patch used for the candidate, dependency lock identity, build-tool versions, Qt binding, and release version. Refresh upstream support evidence at execution time; this plan does not pin future versions.
- Minimum tested OS releases and architectures: Linux x86_64, Windows x86_64, and native macOS Apple Silicon. Name the Linux distribution and desktop/display environment actually tested; do not generalize one successful Linux run to all distributions.
- The supported installation method for each target. A wheel plus source distribution and a documented isolated Python installation is the baseline. Evaluate a native executable bundle if it materially improves delivery; select and test its format before advertising it. Installer formats remain an explicit decision, not an implicit promise of every format.
- Build and test ownership for each native platform, including a named person or arranged session for hands-on macOS checks. Automated ARM64 success alone does not close native usability acceptance.
- The intended artifact channel and availability of the intended package/project name. Preparing local artifacts does not require publication. A public index, GitHub release, tag push, or final remote merge is a later authorized action.
- Existing project license/attribution files and third-party notices to ship with the selected artifacts. Preserve the existing license and record any unresolved distribution question without silently relicensing the project.

Keep missing hardware, unresolved installer compatibility, and failed scientific checks in a blocker table with an owner and next action. An unresolved target remains unvalidated; changing its support claim requires an explicit recorded scope decision.

## Ordered work packages

### 5.1 Finish artifact contents and installed application identity

1. Verify the Phase 2 `src/please/` package, proposed `please` GUI command, and `python -m please` entry point all reach the same maintained application. Retire obsolete launch instructions and duplicate startup/version constants.
2. Package required splash/icon assets and configuration templates. Use the Phase 2 resource abstraction; Python's [package-resource API](https://docs.python.org/3/library/importlib.resources.html) supports access independent of a source-tree path. Include only assets the application actually uses.
3. Define and inspect the wheel and source-distribution manifests. Include license/readme/build metadata; exclude caches, editor files, generated exports, local diagnostics, and the complete research datasets. Record expected content and sizes so unexpected growth is reviewable.
4. Build both distribution types from a clean candidate checkout and then build/install from the extracted source distribution. A wheel that works only when built beside unlisted repository files is a failure.
5. Check imports, resource loading, diagnostics, and application startup outside the checkout with `PYTHONPATH` unset. Resolve the module's installed location to establish that the checkout is not masking missing files.
6. Record the exact release version in one authoritative location and derive display/build versions from it. Historical release headings may keep their historical numbers; current quick starts and UI must agree with the candidate.

The [Python packaging guide](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/) describes standard metadata and GUI entry points. Use the selected backend's documented inclusion rules rather than assuming every repository file belongs in a wheel.

### 5.2 Make supported delivery methods repeatable

1. Use the Phase 2 lock and recorded build-tool versions for the release build. Distinguish the locked development/application environment from wheel metadata: installing a wheel with unrestricted dependency resolution does not automatically use `uv.lock`. Validate both the documented user install and the reference locked environment.
2. If standalone bundles are selected, prototype the smallest application bundle on each claimed OS/architecture, then test image codecs, numerical libraries, Qt plugins, pyqtgraph, and resources. Track recipes and required hooks in the repository rather than relying on manual build-machine state.
3. Do not infer cross-platform bundle validity from one host. For example, [PyInstaller documents platform-specific output](https://www.pyinstaller.org/en/stable/operating-mode.html); if selected, produce and validate each target on that platform. The packager itself is still a decision requiring current compatibility evidence.
4. Exercise the delivery experience that users will receive, including archive extraction or installer behavior, desktop launch where claimed, path names containing spaces/non-ASCII characters, and startup without a developer shell.
5. If signing/notarization or a platform trust prompt affects the selected delivery method, record the actual tested experience and remaining requirement. Do not describe an unsigned local build as an accepted signed installer.
6. Keep automated artifact production distinct from publication. Build, inspect, and review release candidates before enabling any distribution-channel upload.

### 5.3 Replace stale user documentation with executable examples

Update existing documentation in place and add focused pages where necessary. Proposed new paths below are deliverables, not files already present.

| Document | Required content and validation |
| --- | --- |
| `README.md` | Current purpose and supported workflows; supported platforms; shortest verified install/launch path; links to methods, examples, and limitations. Remove unsupported feature/version claims. |
| `INSTALLATION.md` | Exact tested Python/runtime requirements, isolated installation for each advertised method, launch/uninstall steps, expected first screen, and troubleshooting based on observed Qt/display/dependency failures. |
| `USAGE.md` | Actual menu/button names; loading, frame navigation, LEEM hover/pinned curves, regions/line profiles, LEED beams/averaging/background extraction, valid time-series behavior, smoothing/normalization, clear/undo, and export semantics. |
| `Experiment-YAML/Instructions.md` and template | Accepted keys, defaults for legacy files, raw bit depth/endian/header assumptions, suffixes, ordering, axis/frame-count validation, time semantics, and path-resolution policy agreed in Phases 1/3. Valid and rejected examples with actionable errors. |
| `docs/examples/leem.md` and `leed.md` | Portable small fixture, config, numbered UI steps, selected pixel/region, independently checked expected curve, export filename/columns/units, and a comparison of exported numeric values. Include a valid time-series example where Phase 1 supports it. |
| `docs/scientific-methods.md` | Array/display coordinate convention, region inclusion, sum/mean denominators, line sampling, axes, smoothing windows/edges, normalization limits, and relationship between background curves and any subtraction. Link each corrected behavior to its regression evidence. |
| `TestData/Instructions.md` | Working setup for selected repository samples, shapes/frame counts, provenance, location of independently checked expectations, and how large examples differ from routine CI fixtures. Replace the in-place path-rewriting procedure with portable configuration copies. |
| `CONTRIBUTING.md` | `uv` setup, formatter/linter/type/test commands, fixture policy, GUI/manual checks, and topic PRs targeting `codex/modernize-python` until final integration. Document how to reproduce a release build and report a defect. |
| `AGENTS.md` | Concise verified setup/startup/check/build commands, current package layout, and links to contributor/release instructions. Refresh these alongside implementation and remove superseded migration commands; keep them consistent with CI. |
| `RELEASENOTES.md` | Candidate version, supported platforms, removed obsolete dependencies/launch paths, corrected numerical behavior, migration examples, unresolved limitations, and compatibility-policy decisions. Keep earlier history clearly dated. |

Each worked example must specify which settings affect display and which affect exported data. For corrected precision, region means, axes, or smoothing, show a small before/after case only after the historical behavior is reproduced; label erroneous historical values as such. A screenshot alone does not establish numerical correctness.

Audit `README.pdf` and other duplicate documentation. Regenerate any artifact still presented as current, or clearly archive/remove its current-documentation links. A second contradictory installation guide must not remain the recommended route.

### 5.4 Validate the release candidate as a user would

1. Freeze a candidate source revision and identify each built artifact by filename and SHA-256. Record Python, OS/architecture, lockfile identity, and commands with every result.
2. On each claimed platform, install into an empty environment without editable packages, a source checkout on the import path, or a pre-existing developer Qt installation. For standalone bundles, also use a machine/environment without a separately installed Python runtime.
3. Follow the documentation literally from obtaining the artifact through both worked examples and opening the resulting exports. A person unfamiliar with the implementation should perform at least one full walkthrough; record missing assumptions and repair the instructions.
4. Run Phase 3 scientific checks and Phase 4 internal GUI tests against the installed wheel, using test helpers/fixtures outside the checkout and verifying installed import paths. For selected standalone bundles, perform artifact-level workflow, output, and native interaction checks; trace their scientific/internal test evidence to the same source revision and dependency versions. Do not require a new product test interface inside an opaque bundle. Record which checks directly exercised each artifact, and rerun relevant numerical output cases if its dependencies differ.
5. Validate the larger selected LEEM/LEED datasets and the Phase 4 measured responsiveness/memory limits on the declared reference machine. Preserve sample checksums and settings with the result.
6. On macOS Apple Silicon, record native ARM64 interpreter/build identity and a hands-on session covering launch, menus/focus, file dialogs, plotting, export, and quit. Report headless, native GUI, and packaged-app results separately.
7. After fixing an artifact defect, rebuild and rerun the affected acceptance cases against the new hashes. Evidence for an older artifact cannot certify a changed candidate.

### 5.5 Review and prepare the release handoff

1. Consolidate outstanding scientific, GUI, platform, documentation, and distribution issues. Release-blocking data corruption, wrong units/coordinates, install failures, or false success reports must be fixed and reverified.
2. Review all temporary migration exclusions from Phase 2. No maintained first-party module may be absent from the agreed checks; remaining narrowly scoped third-party limitations need an explicit justification and tracked follow-up.
3. Prepare a release record, proposed `docs/modernization/release-acceptance.md`, containing the matrix, artifact hashes, test reports, manual results, scientific change notes, unresolved limitations, and reviewer/date for each accepted gate.
4. Prepare the final integration and release notes against the actual candidate. Preserve a way to retrieve the prior known release and the verified candidate; describe how to recover an installation without altering users' datasets or exports.
5. Present the concrete, verified candidate for the eventual integration into `master` and publication. This planning task does not perform those actions. A missing publication authorization is distinct from an unfinished technical acceptance gate.

## Verification matrix

These are planned checks; suite names and runner commands must be finalized in Phase 2 and recorded in the release runbook.

| ID | Setup/action | Required result |
| --- | --- | --- |
| R5-01 | Build wheel and sdist from the candidate; inspect both archives; rebuild wheel from extracted sdist. | All maintained runtime modules/resources and metadata are present; no local diagnostics/exports/full research data; rebuilt artifact installs and launches. |
| R5-02 | Install the wheel outside the checkout with no editable install; run the documented launch commands. | Both reach the real GUI; installed module paths are outside the checkout; splash/icon resources resolve; no source-relative import requirement. |
| R5-03 | Launch each selected delivery format on each declared OS/architecture. | Usable main window, menus and dialogs; declared native architecture; no missing Qt/image/numerical components. Each matrix cell has its own result. |
| R5-04 | Follow LEEM example: import, navigate, hover/pin, inspect a region curve, and export pinned curves. | Axis and values agree with Phase 3 fixtures; the plotted region result is correct; exported pinned curves have the documented columns, units, and transformation settings. This check does not add region export. |
| R5-05 | Follow LEED example: import, select beam/background, extract/average as documented, export. | Region/background counts and reduction semantics match the contract; exported values match independently checked results. No unimplemented subtraction is implied. |
| R5-06 | Follow supported time-series and smoothing/normalization examples. | Correct seconds/energy labels and values; plotted/exported transformation settings follow the documented contract, including invalid-setting behavior. |
| R5-07 | Installed application in a read-only location; writable input/output folder containing spaces and non-ASCII characters; run diagnostics and exports. | User files appear only at selected/documented writable destinations; no source/install-directory writes or shell-path truncation; useful errors for denied destinations. |
| R5-08 | Wrong path, malformed config/image, undersized raw payload, unwritable export, cancel load/export, then perform a valid operation. | Phase 4 recovery contract holds; no false completion, overwritten inputs, stale dataset/curve mix, or thread left running on exit. Raw-reader limits remain documented. |
| R5-09 | Native macOS hands-on session with the actual candidate. | Menus/focus work without an unexplained application-switch workaround; native dialogs/plot/export/quit work; tester, hardware, OS and artifact hash recorded. |
| R5-10 | Fresh user follows docs without source-tree edits or developer assistance. | Both examples complete and numeric exports can be checked; no in-place tracked-config rewriting, author-specific path, obsolete dependency command, or unexplained step. |
| R5-11 | Compare installed version, UI, filenames, release notes, support table, and evidence. | One candidate identity and accurate claims; historical versions are clearly labeled; all required checks refer to the delivered candidate. |

For the Python distributions, `uv build --no-sources` is a proposed acceptance command to establish build independence from development-only source overrides; [uv documents this build check](https://docs.astral.sh/uv/guides/package/). It does not by itself establish locked build dependencies, usable GUI behavior, or successful distribution. The runbook must supply the exact recorded tool versions and clean-environment installation steps.

## Reviewable PR sequence

1. Artifact/resource/version cleanup and wheel/sdist content tests, reusing the Phase 2 entry points.
2. Selected platform delivery recipes and native installation checks; isolate any packaging-specific repairs from scientific changes.
3. User/method/example documentation and portable sample preparation, verified against the candidate application.
4. Release evidence and final fixes, followed by a clean rebuilt candidate and a review of changed artifact acceptance results.

Documentation may land alongside the implementation it describes. Publication and the final integration are separate from these preparatory PRs and follow the parent plan's authorization boundary.

## Completion criteria

- [ ] The distribution decision names every supported OS/architecture/install method and its tested minimum environment; no undecided installer or platform claim remains hidden in prose.
- [ ] The wheel and sdist pass R5-01/R5-02; every advertised standalone format additionally passes the bundle checks on its own platform.
- [ ] All required cells in R5-03 through R5-09 pass against identified candidate artifacts; missing macOS hands-on access is recorded as an open release gate, not an automated success.
- [ ] A fresh-user walkthrough passes R5-10, including opening and checking LEEM and LEED exports without editing repository data.
- [ ] The supported workflows, formats, units, scientific corrections, historical compatibility policy, and known limitations are described consistently across current docs and examples.
- [ ] Phase 3 numerical evidence and Phase 4 GUI/recovery/performance evidence pass; no temporary exception hides a maintained application path.
- [ ] Release version, source revision, artifact hashes, build recipe, environment identity, check results, and reviewer/date are recorded; R5-11 passes.
- [ ] The reviewed release candidate is ready for the authorized final integration/publication, with technical blockers resolved and any external publication step explicitly distinguished from validation.
- [ ] The commands and prerequisites in `AGENTS.md` have been exercised against the candidate's source checkout and agree with CI, `CONTRIBUTING.md`, and release build instructions; no obsolete migration command is presented as current.

## Handoff to maintenance

Keep the small scientific regressions, installed-artifact checks, and supported-platform matrix in routine maintenance. Dependency updates must rerun the affected scientific/desktop checks; a successful resolver alone is insufficient. New capabilities remain outside this modernization and require separate planning.
