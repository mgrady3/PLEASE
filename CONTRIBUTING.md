# How to Contribute to PLEASE: The Python Low-energy Electron Analysis SuitE
Contributions from Users and interested parties are welcomed and encouraged!
In order to make the PLEASE software package a more well rounded and full featured option for LEEM and LEED analysis input, feedback, and contributions from outside sources are essential. Here are a few guidelines for contributing to this project.

## Modernization setup

The modernization branches use Python 3.15.2 and uv 0.13.12. From the repository
root, run `uv sync --locked`, then
`uv run --locked python -m pytest tests/runtime please/model/tests scripts/tests`.
Build the existing package with `uv build --no-sources`. These commands do not
require a display. Optional notebook tooling is installed with
`uv sync --locked --group notebooks`.

Current uv can provision the pinned Python automatically. See
[runtime evidence](docs/modernization/runtime.md) for verified isolated setup,
interpreter selection, and dependency versions.
On Ubuntu, also install Qt's native EGL dependency from any directory before
running GUI tests or launching the desktop:

```sh
sudo apt-get update
sudo apt-get install --no-install-recommends -y libegl1
```

Offscreen GUI tests still require native Qt libraries. CI installs this package
before running the unchanged runtime checks.
Launch the PyQt6 desktop from the repository root with
`uv run --locked python source/main.py` on a machine with a working display.
The runtime tests exercise a real Qt window offscreen and close it explicitly.
Reader tests use portable resource lookup; their verified commands appear in
the characterization section below. Ruff and ty configuration is deferred to
Phase 2.
The build still packages the existing partial `please` library, not an installed
desktop entry point; packaging the complete application remains Phase 2 work.

Experiment files use ordinary YAML data. Python-specific YAML object tags are
rejected by `safe_load`; this intentional compatibility restriction avoids
constructing Python objects from configuration files. Missing time-series keys
retain their legacy defaults. Invalid schema handling is still Phase 3 work.

### Recording the current baseline

After `uv sync --locked`, run from the repository root:

```sh
QT_QPA_PLATFORM=offscreen uv run --locked python scripts/record_baseline.py /tmp/please-baseline-new
```

Choose an empty output directory. The probe needs no display and leaves tracked
samples unchanged. It records real four-frame imports, plot/export values,
screenshots, timings, and close behavior. See the
[baseline report](docs/modernization/baseline.md) for the reproduced LEED area
defect and limits on performance, scientific, and desktop acceptance.

## Code Guidelines
I generally try to follow the PEP-8 python coding convention. However, I have not adhered to this with 100% strictness. Notable departures include a maximum allowed line length of 120 characters and sometimes unorthodox naming conventions. Many variables and methods in the source code require long names to be adequately descriptive. I favor descriptive naming at the expense of longer lines in the source code. Also, I choose to capitalize the acronyms LEEM and LEED which feature in numerous variable and method names. This sometimes leads to unorthodox naming compared to that suggested by PEP-8. When contributing to this source code, I simply ask that any and all variables, methods, and classes be labeled in a descriptive manner with LEEM/LEED capitalized. Outside of that, I do not ask that you must follow PEP-8 with 100% strictness.

## Discussion
The Issues section on the main repository: https://github.com/mgrady3/PLEASE/issues is a great place for discussion about the codebase, bugs that are present, features that could be added, etc.

## Bug Reports
When reporting bugs, please try to report as much information as possible about your runtime environment the bug itself. Please provide as much detail as possible concerning the minimal steps necessary to reproduce the bug.

To aid the process of reporting bugs in the software, a method is provided to write a text file containing information about the runtime environment being used as well as the general specifications of the hardware for the system running the software. Located in the Help menu, select "Generate User Config File". This will writes two files to the source directory in a folder called "config-info-output". The file contains information concerning your python version, versions of all installed libraries, etc. This information may be useful for tacking down the source of bugs. One file will be called "Environment.yaml" and is only written if you are using the Anaconda python distribution (or Miniconda). The second file will be called "configinfo" and has the current date appended. This contains more information about your runtime environment.

## Contributing Changes
Changes to the code should ideally happen in a separate branch from the master branch. The branch should be given a descriptive name to detail what change or feature is being worked on. I prefer that branches involving code changes, feature additions, and bugfixes be prefixed with 'dev_' to indicate that the branch is a development branch and thus may not be stable or up to date with the master.

### Commit message hook

Commit titles must be at most **50 characters**, including the prefix, and body
lines at most **72 characters**, following the `git-commit-messages` skill.
The repository's `.githooks/commit-msg` checks these limits using only Python's
standard library. It requires Python 3.7 or newer available as `python3` on `PATH`;
the application environment and its scientific/GUI dependencies are unnecessary.

Enable it once per clone, from the repository root:

```sh
git config --local core.hooksPath .githooks
```

Before using this command in an existing clone, inspect `git config --get
core.hooksPath` and the current hooks directory. Configuring a different hooks
directory replaces Git's hook lookup path; preserve any existing hooks. The
tracked hook must be executable on Unix (`chmod +x .githooks/commit-msg`).
This setting is local to the clone and is not automatically copied by cloning.

Check a proposed message or run the hook's tests without creating a repository
commit:

```sh
python3 .githooks/commit-msg /path/to/message.txt
python3 -m unittest discover -s scripts/tests -v
```

Tests use disposable repositories for actual accepted/rejected commit attempts.
The hook reports each offending line, its character count, and its limit; it
does not rewrite the message. UTF-8 Unicode code points are counted, including
spaces and tabs, with LF/CRLF terminators excluded. The first nonblank line is
the title; the first line after Git's comment stripping must also fit the title
limit, so a leading comment cannot disguise an overlong title. Explicit custom
comment markers are supported; `core.commentChar=auto` is rejected because Git
does not pass its selected marker to the hook. Keep the default `#` or configure
an explicit marker. URLs, trailers, comments, and merge/fixup messages receive the
same limits. Other conventions in `AGENTS.md`, including the prefix and required
body, remain review requirements rather than additional hook rules.

The hook deliberately checks the supplied file before cleanup, so cleanup mode
overrides cannot exempt long comment or scissors-section lines. For editor-based
commits, use `git commit --no-status` and omit verbose diff output, or remove
generated commentary that exceeds the limits. Normal Git cleanup varies with
editor use and `--cleanup`; see [Git's cleanup documentation](https://git-scm.com/docs/git-commit#Documentation/git-commit.txt---cleanupmode).
As with other local `commit-msg` hooks, `--no-verify` can bypass it; this is not a
server-side requirement. See [Git's hook documentation](https://git-scm.com/docs/githooks#_commit_msg).

### Code Changes, Bug fixes, and Feature Additions
To contribute a new feature, a refactoring of the code, or a bug fix, please first use the Issue tracker to open a discussion. Here we can choose the best course of action. Generally, if the bug/feature is not something I will work on myself I will ask that you place a pull request (PR). In your PR, you can then create a new branch based off the master with an appropriately named title. You may then make the required changes to any and all files. I will try to review pull requests in a timely manner and determine if the changes should be implemented and merged to the master branch.


### Documentation
I have tried to provide docstrings for all files, classes, and methods in the source code. Sometimes, if a class contains an init() which is fully self explanatory, I provided an empty docstring. The top of each file contains a small header with information about PLEASE and then a few sentences detailing what is contained in that file.

Contributions for documentation are welcome and encouraged. Documentation should try to be descriptive without being overly verbose.

### Testing
For all changes that are not simple and trivial, I prefer that the code be tested across all operating systems if possible. The three OS that I use for testing are OS X (version 9 or higher), Windows 10, and Ubuntu 16.04. If you do not have acces to these OS, please contact me for help in testing the new changes.

### Characterization tests during modernization

Work on modernization topics starts from `codex/modernize-python`; PRs target
that branch or a topic descended from it. Do not target `master` with unfinished
modernization work. This overrides the older general branch guidance above.

After `uv sync --locked`, run from the repository root:

```sh
uv run --locked python -m pytest tests/characterization tests/scientific -q -ra
uv run --locked python -m pytest please/io/tests please/model/tests -q
```

No display is required for this selection. Legacy crop/smoothing and text-worker
checks import PyQt6 from the current-runtime setup. Package reader/model and
directed-line checks need no Qt binding. Strict expected failures identify
reproduced defects; an unexpected pass requires review. Tests create data and relocated YAML under pytest
temporary directories, never by rewriting tracked `TestData` configurations.

Legacy helpers import the locked PyQt6 binding; this selection needs no display
or Qt event loop. Reproduced defects have strict expected failures; an unexpected
pass is a reason to review the defect and remove its marker. Tests create data
and relocated YAML under pytest temporary directories, never by rewriting
tracked `TestData` configurations.
These commands do not claim GUI acceptance or establish Phase 2's CI policy.
The [fixture record](docs/modernization/fixtures.md#running-the-checks) records
current-dependency execution and a relocated-checkout check. Use the current
runtime setup rather than superseded historical dependencies.
See [reader/configuration checks](docs/modernization/reader-config-checks.md)
for legacy import requirements, observed malformed-file behavior, and reproduced
configuration defects. Existing Pillow deprecation warnings remain visible.

The [numerical evidence](docs/modernization/numerical-checks.md) records
independent expected answers and executed line/crop/smoothing/export defects.

For real Qt6 widget/plot characterization, run
`uv run --locked python -m pytest tests/gui -q -ra` from the repository root
after current-runtime setup. Fixtures select the offscreen platform; no display
server is needed. This selection records strict expected failures rather than
changing calculations. The [GUI evidence](docs/modernization/gui-characterization.md)
lists executed cases and separates them from full desktop/platform acceptance.
The selection also exercises real export workers and independently parses
temporary files; see the [export evidence](docs/modernization/export-characterization.md).

### Communication
The most important process of contributing to the PLEASE software package is maintaining communication. The github Issue tracker will be the primary method for discussion, however, I welcome communication via email as needed. Maintaining a constant channel of communication about current issues is important to the future development of this software.
