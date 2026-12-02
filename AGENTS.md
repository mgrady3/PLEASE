## Modernization Guidance

- Follow the [modernization plan](docs/plans/modernization.md) and its phase plans.
- Update this file in the same change that establishes or changes environment setup,
  application startup, test, lint, format, type-check, or build commands. Keep the
  command reference concise and consistent with CI and `CONTRIBUTING.md`.
- Document commands after verifying them against the current implementation. Include
  the working directory, required setup, test selection, and GUI/display requirements
  where relevant; identify known failures explicitly. Keep proposed commands in the
  phase plans until they are available, and replace obsolete instructions as work lands.


## Current modernization environment

From the repository root, use Python 3.15.2 and uv 0.13.12:

- Install the locked runtime and development tools: `uv sync --locked`.
- Run the verified runtime, model, and commit-hook checks:
  `uv run --locked python -m pytest tests/runtime please/model/tests scripts/tests`.
- Build the existing package: `uv build --no-sources`.
- Optional notebook dependencies: `uv sync --locked --group notebooks`.

Use `--python /absolute/path/to/python3.15` when Python is not discoverable.
Current uv can provision the pinned Python automatically; see
[runtime evidence](docs/modernization/runtime.md) for isolated setup and exact
execution results. No global Python installation is changed.
On Ubuntu, install Qt's native EGL dependency before running GUI tests or the
desktop: `sudo apt-get update`, then
`sudo apt-get install --no-install-recommends -y libegl1` (from any directory).
The tests use Qt's offscreen platform and require no display, but still need
native Qt libraries. Start the desktop
from the repository root with `uv run --locked python source/main.py`; it requires
a working display. For bounded headless startup checks, set
`QT_QPA_PLATFORM=offscreen` and use a timeout; a timeout is not shutdown acceptance.
Reader tests use portable resource lookup and pass; see Characterization checks
below for the verified selections and reproduced scientific failures. Ruff and
ty are installed, but their repository-wide enforcement remains a Phase 2 task.

## Current baseline evidence probe

From the repository root after `uv sync --locked`, run
`QT_QPA_PLATFORM=offscreen uv run --locked python scripts/record_baseline.py /tmp/please-baseline-new`.
Use a new or empty output directory. The probe reuses repository fixtures through
temporary copies and records four-frame LEEM/LEED loading, extraction, export,
screenshots, and window close without a display. See the
[baseline report](docs/modernization/baseline.md) for observed scientific defects,
timing limits, exact environment, and full-dataset follow-ups.

## Code Organization

- Break up code into sub-packages to enforce organization and discoverability, e.g.
  UI code should live in a `ui` package, reader/parser code should live in an `io`
  package
- Imports from the same sub-package may be relative. Cross-package imports must be
  absolute. E.g. `from .util import foobar` is ok, `from ...baz.util import foobar` is
  not.
- Imports must be from the code original source, not a re-export. For example if
  `foobar` is declared in module `foo` and imported in module `bar` via
  `from foo import foobar`, all modules should use this same import scheme rather than
  `from bar import foobar` since `bar` is not where `foobar` is declared.
- All non-test non-init modules should include a module level docstring with a single
  sentence explaining what the module does.
- `__init__.py` files should be empty unless there is a strong reason for them to
  contain code.


## Typing

- All non-test public classes and functions must include type hints for parameters and
  return values
- Use numpy convention for docstrings
- When possible create modules for types, e.g. `please/io/type.py` should contain types
  used in the project's io package.


## Testing Guidelines

- Tests should verify a single behavior at a time and must not test implementation
  details
- Keep tests independent, deterministic, short, and fast
- Use mocks for external dependencies
- Avoid duplication of test coverage
- Do not include docstrings in test methods or classes


## Code Comments

- Use comments in code sparingly and only to explain something that is non-obvious
- Avoid using comments as overrides for linter or type-checker rules unless it can not
  be avoided


## PR and Commit Conventions

- Keep the title at most 50 characters, including its prefix, and every body line
  at most 72 characters, as specified by the `git-commit-messages` skill.
- Title must contain a prefix such as `DEV: ` `MAINT: ` `FEATURE: ` `FIX: ` `DOC: `,
  `REFACTOR: `. Example: `FEATURE: add new smoothing algorithm` or
  `FIX: address numerical instability`
- All commits must contain a message with a title and body.


## Commit Message Hook

From the repository root, with Git and Python 3.7+ (`python3`) on `PATH`:

- Enable the tracked hook for this clone: `git config --local core.hooksPath .githooks`.
  Check existing hooks before changing this setting in another clone.
- Check a UTF-8 message file: `python3 .githooks/commit-msg /path/to/message.txt`.
- Run the isolated hook tests: `python3 -m unittest discover -s scripts/tests -v`.
- When using an editor, `git commit --no-status` omits generated file-status lines
  that can exceed the limit. The hook checks all supplied lines, including comments,
  URLs, and trailers, without rewriting the message or exempting merge/fixup titles.

Lengths count Unicode code points, including spaces/tabs; LF/CRLF terminators do
not count. The first nonblank line is the title. The hook enforces line lengths
and rejects an empty message; the remaining commit conventions still require review.
See [contributor instructions](CONTRIBUTING.md#commit-message-hook) for setup details.

## Characterization checks

From the repository root, after the current-runtime setup (`uv sync --locked`):

```sh
uv run --locked python -m pytest tests/characterization tests/scientific -q -ra
uv run --locked python -m pytest please/io/tests please/model/tests -q
```

These checks need no display. The combined suite imports PyQt6 for the legacy
crop/smoothing helpers and text worker; current-runtime setup supplies it.
The package reader/model selection and `tests/scientific/test_lines.py` need no
Qt binding. Strict expected failures identify reproduced defects; an unexpected
pass requires review. Full GUI event collection is separate.
See [fixtures.md](docs/modernization/fixtures.md#running-the-checks) and
[numerical evidence](docs/modernization/numerical-checks.md) for actual counts,
defect reasons and current-runtime verification. Do not recreate the superseded
historical environment for continued implementation.

Legacy reader checks import PyQt6, supplied by the locked environment, but
this selection needs no display or Qt event loop. Strict expected failures
cover reproduced image fidelity, filename filtering, and configuration
validation defects; an unexpected pass must be reviewed. Full legacy GUI
collection is not part of these commands. See
[fixtures.md](docs/modernization/fixtures.md#running-the-checks) and
[reader/configuration checks](docs/modernization/reader-config-checks.md) for
execution evidence and exact defect nodes. Do not recreate the superseded
historical environment for continued implementation.

## Offscreen GUI characterization

After current-runtime setup, run from the repository root:
`uv run --locked python -m pytest tests/gui -q -ra`.
The fixtures choose Qt's offscreen platform and exercise real PyQt6/pyqtgraph
widgets without a display server. Strict expected failures record scientific
and desktop defects; unexpected passes require review. See the
[GUI evidence](docs/modernization/gui-characterization.md) for exact scope,
counts, independent expectations and limitations.
The same selection includes real worker/file exports with mocked dialog choices;
see [export evidence](docs/modernization/export-characterization.md).
