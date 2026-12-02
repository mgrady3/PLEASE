# Current dependency baseline

This report preserves the dependency-only checkpoint below. The subsequent
`codex/phase1-pyqt6-runtime` change resolves its launcher import blocker and adds
the current-runtime checks described at the end of this file.
The portable-fixture change also resolves the recorded reader-test collection
failure; [fixture evidence](fixtures.md#running-the-checks) records the passing
reader selection. The dependency-only results below remain historical evidence.

Recorded 2026-12-02 against application source
`7c385ca53a1b7b1caac6b6c53aeff1ebd75eb0f5`, on the new
`codex/phase1-current-runtime` branch. The original checkout was clean.
The owner explicitly requested current dependencies and no PyQt5. This supersedes
the initial historical-environment investigation; no old environment is required
or recommended here. Numerical algorithms have not changed in this branch.

## Dependency decision and environment

Use standard project metadata, `uv.lock`, and the `uv_build` backend. Runtime
dependencies remain separate from the default development group (pytest, Ruff,
ty) and the optional notebook group (IPython, Jupyter, Notebook). Ruff replaces
the old isort dependency; repository-wide lint/type adoption remains Phase 2.
The lock was resolved with stable releases only. It replaces `poetry.lock`.

| Component | Installed version | Release evidence |
| --- | --- | --- |
| Python | 3.15.2 | [Python release list](https://www.python.org/doc/versions/) |
| uv / build backend | 0.13.12 | [uv](https://pypi.org/project/uv/), [uv_build](https://pypi.org/project/uv-build/) |
| NumPy | 2.5.5 | [NumPy release news](https://numpy.org/news/) |
| SciPy | 1.18.1 | [SciPy](https://pypi.org/project/scipy/) |
| Pillow | 13.0.0 | [Pillow](https://pypi.org/project/pillow/) |
| PyQt6 / Qt runtime | 6.12.1 / 6.12.1 | [Riverbank](https://www.riverbankcomputing.com/software), [PyQt6](https://pypi.org/project/PyQt6/) |
| pyqtgraph | 0.14.0 | [pyqtgraph](https://pypi.org/project/pyqtgraph/) |
| PyYAML | 6.0.4 | [PyYAML](https://pypi.org/project/PyYAML/) |
| Pendulum | 3.3.0 | [Pendulum](https://pypi.org/project/pendulum/) |
| Traits | 7.3.0 | [Traits](https://pypi.org/project/traits/) |
| pytest / Ruff / ty | 9.2.0 / 0.17.6 / 1.0.0 | Resolved and installed versions in `uv.lock` |
| IPython / Jupyter / Notebook | 9.19.1 / 1.1.1 / 7.6.5 | Optional group resolved in `uv.lock`; execution not tested |

The host is Fedora Linux 44, Linux 7.3.4-200.fc44.x86_64, little endian,
AMD Ryzen 9 3900X (12 cores/24 threads), with 32,766,340 KiB physical memory.
This is Linux execution evidence only; Windows and macOS install/desktop
acceptance remain Phase 2/4. The Qt bindings' compile-time `QT_VERSION_STR` is
6.12.0; the installed runtime package is 6.12.1. The final desktop smoke must
record the runtime `qVersion()`.

## Reproduce the environment

With uv 0.13.12 installed, from the repository root:

```sh
uv sync --locked
uv run --locked python -m pytest please/model/tests scripts/tests
uv build --no-sources
```

uv provisions Python 3.15.2 automatically when needed. Use
`--python /absolute/path/to/python3.15` on `uv sync` and `uv build` if using an
existing interpreter outside the search path. `uv run` uses the synchronized
project environment. `.python-version` selects the verified patch version.
`uv.lock` records transitive versions and artifact hashes; later upgrades should
update the lock and rerun the scientific baseline.

The host's older uv 0.12.5 lacked a managed Python 3.15.2 build. An initial local
source build supplied Python 3.15.2 for dependency imports and the first test run.
Upgrading uv to 0.13.12 removed that catalog limitation; the clean verification
below used its managed Python download. No source build is needed to reproduce
the final setup.

These exact commands ran from the repository root; uv itself was installed at
`/tmp/please-uv-bin/uv` using an isolated `uv tool install uv==0.13.12`:

```sh
UV_CACHE_DIR=/tmp/please-uv-cache UV_PYTHON_INSTALL_DIR=/tmp/please-current-python UV_PYTHON_BIN_DIR=/tmp/please-current-python-bin /tmp/please-uv-bin/uv python install 3.15.2
UV_CACHE_DIR=/tmp/please-uv-cache UV_PYTHON_INSTALL_DIR=/tmp/please-current-python UV_PROJECT_ENVIRONMENT=/tmp/please-current-verify-env /tmp/please-uv-bin/uv sync --locked
UV_CACHE_DIR=/tmp/please-uv-cache UV_PYTHON_INSTALL_DIR=/tmp/please-current-python UV_PROJECT_ENVIRONMENT=/tmp/please-current-verify-env /tmp/please-uv-bin/uv run --locked python -m pytest please/model/tests scripts/tests
UV_CACHE_DIR=/tmp/please-uv-cache UV_PYTHON_INSTALL_DIR=/tmp/please-current-python /tmp/please-uv-bin/uv build --no-sources
```

The temporary paths can be replaced with any writable paths. No activation,
global package installation, sample YAML rewriting, or network data fixture is
required. Dependency installation itself requires network access or a populated
uv cache. The optional notebook group was resolved but not installed in this
baseline environment.

## Executed results and explicit limits

| Check | Actual result |
| --- | --- |
| Locked sync | Resolved 114 packages; built the editable project; installed 21 default runtime/development packages. |
| Dependency imports | NumPy, SciPy, Pillow, PyYAML, Traits, Pendulum, pyqtgraph, and PyQt6 imported successfully on Python 3.15.2. |
| Model and hook tests | 24 collected, 24 passed, 0 failed, 0 skipped, 0 expected failures. |
| Existing package build | Built `dist/please-2.0.0.tar.gz` and `dist/please-2.0.0-py3-none-any.whl`. |
| Existing reader suite | 0 collected, two collection errors: `ModuleNotFoundError: No module named 'pkg_resources'` in `test_readers.py` and `test_utils.py`. Portable-fixture work owns replacing these obsolete test resource lookups. |
| Legacy launcher | `uv run --locked python source/main.py` exits 1 at line 18: `ModuleNotFoundError: No module named 'PyQt5'. Did you mean: 'PyQt6'?`. A separate source compatibility change owns PyQt6 startup. |

CI now uses Python 3.15.2, uv, the locked default environment, the verified
24-test selection, and package build. It runs for PRs into the integration branch
and all `codex/` topic branches, while retaining the existing `master` push/PR
checks for eventual integration. Package reader checks and new characterization suites
must be added as their separate portable-fixture changes land; this bounded job
does not claim complete regression coverage. Ruff/ty are available but are not
yet repository-wide gates. The wheel still contains the existing partial
`please` library; it is not an installed desktop application.

No GUI success, LEEM/LEED import, extraction, export, or performance acceptance
is claimed at this dependency-only boundary. The separate PyQt6 source branch
must record startup and workflow evidence in `docs/modernization/baseline.md`.
This dependency update is required by the owner's direction; scientific
corrections still need the Phase 1 contract and separate Phase 3 review.

## CI action-reference verification

The first published dependency PR run stopped before setup because the
`astral-sh/setup-uv@v10` major-version alias does not exist. On 2026-12-02,
`gh api repos/astral-sh/setup-uv/git/ref/tags/v10` returned HTTP 404. The workflow
now pins the verified `v10.4.1` commit
`2a39bcff78b189a5800d31cfcf0205c7a3e8381e`; its `action.yml` declares both
`version` and `enable-cache`, so the current uv 0.13.12 pin is unchanged.

The other references were also checked through GitHub's refs API:
`actions/checkout@v7` resolves to
`3d3c42e5aac5ba805825da76410c181273ba90b1`, and
`actions/setup-python@v7` resolves to
`6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`. The latter's manifest declares the
used `python-version-file` input. All three manifests use Node 24. This is
reference/input validation, not a substitute for a successful hosted CI rerun.

## PyQt6 source compatibility checkpoint

The descendant source change imports PyQt6 throughout the legacy application,
uses scoped Qt6 enums, imports actions from `QtGui`, uses file dialogs from
`QtWidgets`, and enters the event loop with `exec()`. It replaces the removed
NumPy binary `fromstring` API with `frombuffer(...).copy()`, preserving unsigned
values, byte-order interpretation, and writable-array behavior. None of the
extraction, averaging, smoothing, normalization, or axis formulas changes.

PyYAML 6 requires an explicit loader. `Experiment.fromFile` and its historical
helper now use `safe_load`: ordinary data-only experiment YAML retains its
semantics, while Python-specific YAML tags intentionally raise
`yaml.constructor.ConstructorError`. This is an explicit configuration safety
change, not a promise of complete schema validation.

From the repository root after `uv sync --locked`:

```sh
uv run --locked python -m pytest tests/runtime please/model/tests scripts/tests
uv run --locked python source/main.py
```

The first command passed all 34 tests on Python 3.15.2, PyQt6 6.12.1, Qt runtime
6.12.1. The tests include real offscreen window construction, file-dialog cancel,
and close; ordinary LEEM/LEED configuration defaults; rejection of Python YAML
tags; and an unsigned 16-bit binary read above 255. Subprocess isolation prevents
the legacy `source/please.py` module from shadowing the package during other tests.
CI runs the same 34-test selection. Fresh review additionally reproduced two
Qt6 enum regressions: configuration-window construction passed integer `0` to
`setCheckState`, and four selection handlers compared mouse-button flags with
integer `2`. The corrected code uses `setChecked(False)` and
`Qt.MouseButton.RightButton`. Regressions open the actual configuration window
and generate real Qt/pyqtgraph right-click events for all four handlers; these
events must leave selections unchanged. A bounded audit found no other integer
arguments/comparisons at the application's Qt enum call sites; the existing
checkbox `stateChanged(int)` callback continues to receive an integer.

The desktop command requires a display. The bounded command
`timeout 10s env QT_QPA_PLATFORM=offscreen uv run --locked python source/main.py`
reached the event loop and was stopped by the timeout (124), with only Qt offscreen
`propagateSizeHints` warnings. That is startup evidence, not graceful-shutdown
acceptance. The direct runtime test explicitly closes the window successfully.
Current real-data workflow and performance evidence belongs in the separate
baseline report; full desktop/platform acceptance remains open.

## Ubuntu native Qt prerequisite

GitHub Actions run [46966373545](https://github.com/mgrady3/PLEASE/actions/runs/46966373545)
on Ubuntu 26.04 passed 28 checks and failed six GUI checks while importing PyQt6:
`ImportError: libEGL.so.1: cannot open shared object file: No such file or directory`.
The failure occurs before window construction; selecting Qt's offscreen platform
does not remove its native library dependencies.

Ubuntu's [libegl1 package](https://packages.ubuntu.com/resolute/libegl1) supplies
the EGL runtime; its verified [amd64 file list](https://packages.ubuntu.com/en/resolute/amd64/libegl1/filelist)
contains `/usr/lib/x86_64-linux-gnu/libEGL.so.1`. From any directory on Ubuntu,
install it before running Qt:

```sh
sudo apt-get update
sudo apt-get install --no-install-recommends -y libegl1
```

CI now runs these commands before the same runtime checks. No tests are skipped,
and Python dependency versions and application source are unchanged. The local
Fedora environment passes all 34 checks; the Ubuntu package setup must still be
confirmed by a hosted CI rerun. This prerequisite does not establish interactive
desktop support on every Linux display or graphics stack.
