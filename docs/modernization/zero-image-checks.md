# All-zero encoded image precision checks

Executed 2026-12-02 against base
`e8d4aca46584649cd80c2b18e666052b7903bd64`. This closes the encoded uint16
zero-image coverage gap in the Phase 1 raw/image fidelity checklist and
the independent expectation in `scientific-contract.md` at `25e7765`.
It changes no production algorithms and does not resolve the defects.

The existing portable `write_image` helper encodes a literal 2-by-3 zero
array with `bits=16`, separately for PNG and TIFF. Expected values, shape,
and unsigned 16-bit dtype come from fixture construction, not from either
reader or from the maximum pixel value. Tests call the actual package
`read_image_data` and legacy `read_img` functions without mocks. Value
checks remain unmarked and therefore catch corruption even while dtype
defects remain expected failures.

## Focused checks

Working directory: `/tmp/please-zero-image`, an isolated sparse checkout.
Existing environment: `/tmp/please-current-verify-env` (no installation or
dependency changes). These tests need no display or Qt application.

```sh
/tmp/please-current-verify-env/bin/python -m pytest tests/scientific/test_zero_image_precision.py -q -rx
```

Before markers: **4 passed, 4 failed**, with all four failures at the dtype
assertion. After markers: **4 passed, 4 strict xfailed**, no skips.
Each marker accepts only `AssertionError`; an unexpected pass fails the
suite. Fixture creation and production reader exceptions are not masked.
Four existing Pillow `Image.getdata()` deprecation warnings remain.

All nodes below have the prefix
`tests/scientific/test_zero_image_precision.py::`.

| Exact node suffix | Result | Evidence / defect |
| --- | --- | --- |
| `test_zero_image_preserves_values[png16-package]` | PASS | Exact 2-by-3 zero values and shape |
| `test_zero_image_preserves_values[png16-legacy]` | PASS | Exact 2-by-3 zero values and shape |
| `test_zero_image_preserves_values[tiff16-package]` | PASS | Exact 2-by-3 zero values and shape |
| `test_zero_image_preserves_values[tiff16-legacy]` | PASS | Exact 2-by-3 zero values and shape |
| `test_zero_image_preserves_declared_dtype[png16-package]` | XFAIL | PHY-001: expected uint16, actual uint8 |
| `test_zero_image_preserves_declared_dtype[png16-legacy]` | XFAIL | IO-004: expected uint16, actual uint64 |
| `test_zero_image_preserves_declared_dtype[tiff16-package]` | XFAIL | PHY-001: expected uint16, actual uint8 |
| `test_zero_image_preserves_declared_dtype[tiff16-legacy]` | XFAIL | IO-004: expected uint16, actual uint64 |

The package reader's grayscale conversion loses declared precision
(PHY-001). The legacy reader also performs that conversion, then chooses
uint64 from a zero maximum (IO-004). Correcting only maximum-based dtype
guessing is insufficient; both readers must retain the encoded depth.
Phase 3 owns the scientific corrections.

## Non-GUI regression checks

```sh
/tmp/please-current-verify-env/bin/python -m pytest tests/characterization tests/scientific please/io/tests please/model/tests -q
```

Result: **124 passed, 50 strict xfailed**, no failures/skips, 26 existing
Pillow deprecation warnings. The initial sparse checkout omitted repository
sample files, producing four `FileNotFoundError` failures; restoring the
manifest's four configurations and eight selected frames resolved these
checkout-only failures before the reported successful run. No tests or
production code were changed to accommodate absent data.
