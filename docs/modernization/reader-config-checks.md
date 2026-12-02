# Legacy reader and configuration checks

Executed 2026-12-02 on fixture base
`5914b5d3405556c94346310d345a8b3083f00301`, including Qt6 source compatibility
at `c279b9c5fac0c758562bbabdf53f6be742160f94`. These tests call
`LEEMFUNCTIONS.process_LEEM_Data`, `read_img`, `get_img_array`, and
`Experiment.fromFile/toFile` directly. They do not replace reader calculations,
patch YAML loading, or modify production numerical code.

## Invocation and results

From the repository root after `uv sync --locked`:

```sh
uv run --locked python -m pytest tests/characterization tests/scientific please/io/tests please/model/tests -q -ra
```

The executed interpreter was `/tmp/please-current-verify-env/bin/python`, with
CPython 3.15.2, NumPy 2.5.5, Pillow 13.0.0, PyYAML 6.0.4, PyQt6/Qt 6.12.1,
Traits 7.3.0, and pytest 9.2.0. Legacy helpers import PyQt6, but these checks
create no application/widgets and need no display or Qt event loop.

The four added modules collect **70 tests: 43 passed, 27 strict xfailed**.
Together with fixture/package tests, this branch collects **110 tests:
81 passed, 29 strict xfailed, no skips**. This count excludes the separate
numerical/GUI characterization branch. There are 22 visible Pillow warnings
from the existing `Image.getdata()` call; its API replacement is runtime
maintenance work, not part of these characterizations.

Before adding markers, the first run yielded 43 passes and 26 intended failures;
the later time-without-energy case was separately executed and failed at its
expected state assertion. Each marker names a defect and restricts the accepted
failure exception. An unrelated import, parsing, or I/O error cannot silently
turn into an expected assertion failure. An unexpected pass fails the suite.

## Passing evidence

| Actual callable and test module | Observed result |
| --- | --- |
| Raw stack reader; `test_legacy_readers.py` | Both unsigned 8/16-bit depths, both L/B byte orders, header/no-header, and zero frames preserve literal values and declared item size. A payload one byte short raises `ValueError`. |
| Raw stack order/coordinates | `D[r,c,k]=100*k+10*r+c` retains `(3,4,4)` and point `[23,123,223,323]`. Hidden raw files and an ordinary `png` directory are ignored. Names `frame1`, `frame10`, `frame2` retain lexical order, with values `[100,1000,200]`. |
| Raw header ambiguity (`IO-002`) | Reading the 2×3 literal as 1×3 returns `[[256,4096,65535]]`. The wrong first row is indistinguishable from an opaque header. This is a format limitation, not corruption validation. |
| Individual image reader | 8-bit PNG/TIF/TIFF and uppercase suffixes retain values. Constant JPEG/JPG files load at value 100; this does not claim arbitrary JPEG losslessness. RGB primaries become `[76,150,29]` by the existing luma conversion. |
| Image stack reader | TIF/TIFF fallback works; unpadded names retain lexical order; differing frame dimensions raise `ValueError`. Empty image directories return `None`; empty raw directories raise `IndexError`. These are observed failure surfaces, not approved error UX. |
| `Experiment.fromFile`; `test_experiment_config.py` | Omitted time flags mean energy with default time step 1; time scans use explicit 0.25 or omitted-key default 1. Image configurations with a bit size do not need byte order. |
| YAML safety and malformed input | The current safe-loader repair rejects `!!python/tuple` with `ConstructorError`; missing files raise `FileNotFoundError`. Empty/null/list documents and `Experiment: null` raise `TypeError`. `CFG-001` is repaired in the current runtime; no loader monkeypatch or runtime xfail is used. |
| `Experiment.toFile` | Ordinary GUI-shaped inputs round-trip type, path, dimensions, raw metadata, energy values and time values through the actual writer/parser. |

Fixture definitions and provenance remain in [fixtures.md](fixtures.md).
Only test temporary directories receive raw/image files, YAML, and writer output.

The subsequent [all-zero encoded image checks](zero-image-checks.md) cover
declared uint16 PNG/TIFF values and dtype through both actual readers,
with exact nodes and separate PHY-001/IO-004 reproductions. Their counts
are recorded separately from the historical results above.

## Reproduced contract mismatches

Every node below is under `tests/scientific/`. Intended values come from literal
fixture values or the scientific contract, independently of production output.

| ID | Exact test node | Intended and observed outcome |
| --- | --- | --- |
| PHY-001 | `test_legacy_image_contract.py::test_legacy_image_reader_preserves_sixteen_bit_pixels` (`.png`, `.tif`, `.tiff`) | Preserve `[256,4096,65535]`; actual lower row `[255,255,255]`, assertion failure. |
| IO-004 | `test_legacy_image_contract.py::test_legacy_zero_image_keeps_unsigned_eight_bit_dtype` | Declared 8-bit zero image stays uint8; maximum-based guessing produces uint64, assertion failure. |
| IO-001 | `test_legacy_image_contract.py::test_legacy_raw_stack_accepts_uppercase_dat_suffix` | `.DAT` is an accepted case variant; current lowercase filter leaves an empty list and raises `IndexError`. |
| IO-001 | `test_legacy_image_contract.py::test_legacy_image_stack_accepts_case_variant_suffix` | `.PNG` loads when PNG is requested; actual result `None`, assertion failure. |
| IO-001 | `test_legacy_image_contract.py::test_legacy_image_stack_excludes_hidden_frames` | One visible frame `[[[10]]]`; actual stack `[[[50,10]]]` includes hidden `.hidden.png`, assertion failure. |
| CFG-002 | `test_config_contract.py::test_configuration_rejects_invalid_settings` (16 parameter cases) | Reject invalid boolean/type/enum/depth/order/dimensions/step/nonfinite settings before use; every case loads without a validation error. `pytest.raises` fails. Energy validation cases are energy scans; time-step cases are time scans. |
| CFG-002 | `test_config_contract.py::test_image_configuration_loads_without_raw_only_settings` | Image without raw bit/order fields loads `(3,4)` dimensions; missing `Bit Size` leaves `('', '')`, assertion failure. |
| CFG-002 | `test_config_contract.py::test_invalid_reload_does_not_partially_replace_settings` | Invalid reload preserves prior name `synthetic`; actual name becomes `replacement` before missing-key handling, assertion failure. |
| CFG-002 | `test_config_contract.py::test_time_configuration_does_not_require_an_energy_range` | Time-only metadata retains `(True,0.25)`; missing energy section leaves defaults `(False,1.0)`, assertion failure. |
| CFG-002 | `test_config_contract.py::test_configuration_writer_escapes_quoted_paths` | Quoted directory name round-trips; handwritten quoting produces invalid YAML and `ParserError`. |

Phase 3 owns scientific reader/configuration corrections, and Phase 4 owns their
recoverable GUI error presentation. This branch supplies reproductions and
acceptance routes; it does not fix these behaviors or claim desktop acceptance.
