# Portable characterization fixtures

Recorded 2026-12-02 against `7c385ca53a1b7b1caac6b6c53aeff1ebd75eb0f5`.
This record covers fixture identity and reader tests, not desktop acceptance.
All generated files live in pytest temporary directories. No test invokes
`TestData/config_test_data.py` or edits the bundled experiment files.

## Small independent fixtures

`tests/fixtures/synthetic.py` writes raw payloads using Python's `struct`,
independently of the NumPy readers. Pillow writes lossless TIFF/PNG containers;
the expected pixel values come from the literals below, not another reader.
Container bytes can vary with Pillow versions; pixel arrays and raw payload
hashes are the stable scientific identities.

| Fixture | Definition | Independent expectation |
| --- | --- | --- |
| Unsigned 16-bit image | `[[0,1,255],[256,4096,65535]]`, shape `(2,3)` | Every value survives raw/TIFF/PNG reads; exact equality |
| Unsigned 8-bit image | `[[0,1,2],[127,254,255]]`, shape `(2,3)` | Every value survives accepted lossless reads |
| Zero image | Six zeros, declared 8 or 16 bits | Shape `(2,3)` and declared unsigned item size, regardless of maximum value |
| Non-square stack | `D[r,c,k]=100*k+10*r+c`, `(3,4,4)` unsigned 16-bit | Point `(2,3)` gives `[23,123,223,323]`; inclusive rows 0–1, columns 1–2 give sums `[26,426,826,1226]` and means `[6.5,106.5,206.5,306.5]` |
| Four-frame experiment | Energy min `-0.1`, step `0.1`; optional time step `0.25` | Energy `[-0.1,0,0.1,0.2]`; time `[0,0.25,0.5,0.75]` |

The headerless 16-bit image payload has these SHA-256 identities:

- Little endian: `a45b16c322621043f49e4b7e54bf0be8662d7d93e3f7943256828370359f5a22`.
- Big endian: `8e683aeeb351d1e4e14b29c47a6a696c6efe32daba707af60a14739c33051fd8`.

Raw checks cover both byte orders, 8/16-bit declarations, opaque/no headers,
zero data, and a payload one byte too short. The opaque-header reader cannot
detect an incorrectly smaller declared height: reading the 2×3 fixture as 1×3
returns its final row and treats the first row as a header. This is observed
ambiguity (`IO-002`), not evidence that arbitrary corrupt files are validated.

The package image reader preserves the 8-bit fixtures. The 16-bit PNG and TIFF
tests reproduce `PHY-001`: `convert('L')` returns
`[[0,1,255],[255,255,255]]`. Their independent correct-value assertions are
strict expected failures restricted to `AssertionError`. An unexpected pass
fails the suite. Production numerical code is unchanged.

## Repository sample inventory

`tests/fixtures/repository-samples.json` records repository-relative filenames,
counts, dimensions, byte order, selected-file SHA-256 hashes, inferred header
lengths, selection coordinates, and pixel values. Counts are executed filesystem
observations. Pixel samples were independently decoded with `struct.unpack`
from the configured payload at the end of each file; these preserve observed
sample identity and do not validate instrument header semantics.

| Sample | Raw directory and count | Shape, type | Axis and selected subset |
| --- | --- | --- | --- |
| Actual LEEM | `TestData/ActualDatasets/LEEM/Data`, 300 | `(600,592)`, uint16, L | −9.9 to 20.0 by 0.1; first two lexical names use −9.9, −9.8 |
| Actual LEED | `TestData/ActualDatasets/LEED/Data`, 260 | `(544,576)`, uint16, L | 20.0 to 149.5 by 0.5; first two names use 20.0, 20.5 |
| Generated LEEM | `TestData/TestDataSets/LEEMTestData/dat`, 100 | `(600,600)`, uint8, B | YAML 0 to 100 by 1 implies 101 samples; copied two-frame subset uses 0, 1 |
| Generated LEED | `TestData/TestDataSets/LEEDTestData/dat`, 100 | `(600,600)`, uint8, B | Same 100/101 mismatch; copied subset uses 0, 1 |
| Package fixtures | `please/io/tests/data`, one raw and one PNG | `(600,592)`; raw uint16 L; PNG opens in mode `I;16` with Pillow 13.0.0 | Individual frames; no axis metadata supplied |

Actual LEEM's `Data/png` subdirectory is not a raw frame. Selection uses only
`.dat` files and does not recursively collect the PNG directory. The generated
names are unpadded: full lexical order is `test0`, `test1`, `test10`, ... .
The original generated YAML endpoint mismatch is retained as evidence, while
the local subset YAML explicitly describes its two copied files.

The package raw and PNG files have the same basename but contain different
values. At `(0,0)`, `(300,296)`, `(599,591)`, raw values are `[96,981,105]` and
stored PNG values are `[70,12630,198]`. They are not a paired fidelity oracle.
Keep the existing shape tests and use the synthetic values for precision.

Existing data came from this repository; acquisition details and independent
redistribution permission are not established. The repository has a GPL-3.0
license, but this record does not infer additional permission for experimental
data. Tests reuse the existing local files and download no scientific data.
New synthetic fixtures are defined by the literal arrays/formula above.

`copy_sample_subset` copies only the first two selected raw files and writes a
new YAML file with an absolute temporary data directory and corresponding
two-frame energy range. The portability test changes working directory before
loading all four subsets, verifies hashes and sample values, and compares the
original YAML bytes afterward. Full datasets remain opt-in manual evidence.

## Running the checks

From the repository root, using the locked current-runtime environment:

```sh
uv sync --locked
uv run --locked python -m pytest tests/characterization tests/scientific -q -ra
uv run --locked python -m pytest please/io/tests please/model/tests -q
```

No display, application installation, or source-file rewriting is needed. The
complete selection imports PyQt6 for legacy helper and text-worker tests; the
package reader/model and directed-line checks need no Qt binding. See
[numerical evidence](numerical-checks.md) for the expanded selection and results.
The locked setup follows the owner's 2026-12-02
instruction to update dependencies and use PyQt6. Do not recreate the earlier
historical environment for continued implementation.

Historical execution on 2026-12-02, before that instruction: the new selection
collected 28 tests, with **26 passed,
2 strict expected failures, 0 skipped**. The retained package reader/helper and
model selection collected **12 passed**. A second isolated environment produced
the same combined **38 passed, 2 xfailed** result. That environment was Linux
x86_64, CPython 3.9.25, NumPy 1.20.3, Pillow 8.2.0, PyYAML 5.4.1, Traits 6.2.0,
and pytest 8.4.2; it contained no Qt binding. This is an executed result under
superseded dependencies, not acceptance of the requested current runtime.
`pkg_resources` was absent in that environment; existing test-only resource
lookups now use `Path(__file__)`, preserving their assertions.

Fixture-only current-runtime verification on 2026-12-02, before the numerical
helper expansion, used Linux x86_64, CPython 3.15.2,
NumPy 2.5.5, Pillow 13.0.0, PyYAML 6.0.4, Traits 7.3.0, and pytest 9.2.0.
The combined selection again produced **38 passed, 2 strict xfailed, 0 skipped**.
Both 16-bit image reproductions still fail at the intended pixel comparison.

Relocation was executed by archiving the tracked tree into
`/tmp/please-relocated-fixtures` and running the following from `/tmp`:

```sh
/tmp/please-current-verify-env/bin/python -m pytest /tmp/please-relocated-fixtures/tests/characterization /tmp/please-relocated-fixtures/tests/scientific /tmp/please-relocated-fixtures/please/io/tests /tmp/please-relocated-fixtures/please/model/tests -q -ra
```

It also produced **38 passed, 2 strict xfailed, 0 skipped**. Empty package markers
keep absolute-path test collection bound to that checkout, even if another
checkout is installed editable in the environment. Sample paths resolve
relative to the fixture module; no committed developer path is used.
`git diff --exit-code -- TestData` passed after the checks.

Direct line, crop, smoothing, and text-worker production paths have now executed;
see [numerical evidence](numerical-checks.md) for their checks and reproduced
defects. Legacy stack readers and experiment parsing, plus GUI extraction,
normalization, axes, and export workflows belong to separate focused changes.
This fixture record alone does not claim those workflows have executed.
