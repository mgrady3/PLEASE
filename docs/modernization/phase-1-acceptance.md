# Phase 1 requirement acceptance mapping

Reconciled 2026-12-02. Status: implementation and test evidence PR-ready;
owner final review and merge acceptance remain pending. Root review of this
focused documentation change is a separate prerequisite to publication. This documentation
branch targets `codex/phase1-scientific-contract`, not `master`. Companion
runtime, tests and evidence must land together before merge acceptance.
No scientific algorithm correction is authorized by this record.

The owner approved corrected scientific defaults with explained before/after
release notes, and required current dependencies without PyQt5. The current
PyQt6 baseline replaces the planned historical-environment attempt; it is not
historical-runtime acceptance. Native desktop and other-platform acceptance,
full-size performance measurements and Phase 3 corrections remain separate.

## Completion gates and review evidence

All dates below are 2026-12-02. Codex implementation agents produced the linked
records; the independent Phase 1 completion auditor checked every numbered
plan step, scientific case-table row and completion gate. Root orchestration
retains final review responsibility. The locked Linux environment is CPython
3.15.2, NumPy 2.5.5, Pillow 13.0.0, PyQt6/Qt 6.12.1, PyYAML 6.0.4,
Traits 7.3.0 and pytest 9.2.0. GUI fixtures use Qt offscreen; no display is
required, but native Qt/EGL libraries are. Detailed hardware and versions are
in [baseline](baseline.md) and [runtime](runtime.md).

| Gate | Source / fixture / independent expectation | Executed command or review and result | Reviewer / remaining boundary |
| --- | --- | --- | --- |
| Workflow inventory | [Inventory](workflow-inventory.md), [contract](scientific-contract.md), [ledger](known-defects.md); README/USAGE and actual entry points reconciled | Full-plan audit checks loading, LEEM/LEED, transformations, axes, export and peripheral rows; every uncertain row has disposition and owning phase | Independent completion auditor; owner final review pending |
| Isolated baseline | Baseline source `5914b5d3405556c94346310d345a8b3083f00301`, evidence branch `e8d4aca46584649cd80c2b18e666052b7903bd64`; first four lexical LEEM/LEED raw frames, hashes/axes/selections in [JSON](evidence/current-baseline/baseline.json) | `QT_QPA_PLATFORM=offscreen uv run --locked python scripts/record_baseline.py /tmp/please-baseline-new`; recorded LEEM/LEED loading, actual extraction/export, screenshots and explicit window close; PHY-002 reproduced | Baseline agent and completion auditor; automated offscreen evidence, not native manual acceptance |
| Portable fixtures | [Manifest](fixtures.md); literal arrays, four repository subsets with adjusted axes, temporary absolute-path YAML and hashes | Recorded relocated checkout run from `/tmp`: 38 passed, 2 strict xfailed; portability checks also execute in final combined suite; tracked `TestData` unchanged | Fixture agent and completion auditor; original acquisition/redistribution uncertainty remains disclosed |
| Executable characterization | Reader/config `7cd480d`, numerical `6f20ee4`, GUI `9bd732d`, export `9e8657a`, plus gap revisions below; literal raw/image arrays, non-square stacks, inclusive regions, all line octants, axes, smoothing ramp/impulse, normalization and CSV parsing | Combined command/results below; strict xfails assert intended answers and unexpected passes fail; no skipped/runtime-blocked collected cases | Final integration agent and completion auditor; xfails are reproduced defects, not scientific passes |
| Scientific contract | Contract `25e7765`; SC-ARRAY, FRAMES, READERS, EXTRACT, LINES, TRANSFORMS, TIME-OUTPUT and CONFIG | Full-plan audit matches all required decisions and independent expected answers; opaque-header ambiguity and unverified scopes remain explicit | Independent completion auditor; Phase 3 must meet intended answers before output-changing acceptance |
| Compatibility and tolerances | Owner corrected-defaults decision; exact integer/order comparisons and per-operation float rationale in contract | Independent review of literal/reference oracles and tolerances; background CSV uses rtol=atol=1e-12; release notes required for corrections | Completion auditor; owner final review pending, no speculative historical mode |
| Known defects | [Ledger](known-defects.md); exact tests, intended/observed output, source checkpoints and phase owners | Gap reconciliation adds zero uint16 PNG/TIFF and every background export row; static claims remain labeled, not marked xfail | Completion auditor and final integration agent; Phase 3/4 correction/remediation work remains open |
| Performance | Four-frame baseline timings/RSS/hardware, same fixture and settings as baseline JSON | Actual load/hover/extraction/average/export/close measurements; dated full 300/260-frame follow-up assigned to Phase 2 | Baseline agent and completion auditor; full cold/warm repetitions precede Phase 4 budgets, no invented release threshold |
| Contributor commands | Integrated `AGENTS.md`, `CONTRIBUTING.md`, runtime and fixture records; current locked setup and Qt prerequisites | Runtime/model/hooks are included in combined selection; documented characterization/GUI selections are covered; commands preserve source samples | Final integration agent and completion auditor; repository-wide lint/type enforcement remains Phase 2 |

## Final combined verification

Executed 2026-12-02 from `/tmp/please-stack-combined`, clean disposable
integration revision `ba42e6b1b3218c56cc7c1a5e05759f11d74d1afe`:

```sh
/tmp/please-current-verify-env/bin/python -m pytest tests/characterization tests/scientific tests/gui tests/runtime please/io/tests please/model/tests scripts/tests -q -ra
```

Result: **177 passed, 94 strict xfailed, 0 skipped, 0 failures/errors**,
26 existing warnings, 16 passed subtests, exit 0 (7.79 seconds).
The preserved [complete pytest output](evidence/phase-1-final/pytest.log)
records every expected-failure node and reason. This is one combined run;
separate branch counts are not summed. The interpreter is the existing locked
current-runtime environment documented in baseline/runtime, with no dependency
changes for this run. `git diff --exit-code -- TestData` passed afterward and
the integration working tree remained clean.

The tested revision combines prior integration
`69be18ef1ed7bb1e92717ae8f3da95dd56e68d3c` (including contract
`25e7765aa6083c7ab0048893279311e5b8ddb5ab`) with these source commits:

- `f4946cfa06755bdf6c9bd25a7e2b370923e073d0`: zero uint16 image coverage.
- `2954ee4c85e84c731a4076a50f1d2f1799942a07`: independent background values.
- `d5ca8362a37bc9ebe276e1103454549e84a2e475`: prerequisite failure guards.

To reproduce from a clean checkout, use the published source revision
`d5ca8362a37bc9ebe276e1103454549e84a2e475` from
[background oracle PR #27](https://github.com/mgrady3/PLEASE/pull/27).
From a clone of this repository, fetch that PR and create a detached worktree:

```sh
git fetch origin refs/pull/27/head
git worktree add --detach /tmp/please-phase1-reproduce d5ca8362a37bc9ebe276e1103454549e84a2e475
cd /tmp/please-phase1-reproduce
uv sync --locked
uv run --locked python -m pytest tests/characterization tests/scientific tests/gui tests/runtime please/io/tests please/model/tests scripts/tests -q -ra
```

Use an unused worktree path and the documented native Qt prerequisites. This
published revision already contains all runtime, test and script changes;
the unpublished disposable integration ancestors are not needed. On 2026-12-02,
`git diff --exit-code d5ca836 ba42e6b -- source please tests scripts` and the
same comparison for `pyproject.toml uv.lock tox.ini` both exited 0. Therefore
the published source, selected tests and locked environment match the recorded
run at `ba42e6b`; the preserved log still identifies the actual executed
revision. This source-equivalence check did not rerun the suite.

For the combined documentation view, optionally merge published contract
revision `25e7765aa6083c7ab0048893279311e5b8ddb5ab` from
[contract PR #21](https://github.com/mgrady3/PLEASE/pull/21) into that disposable
worktree. It is not required to run the tests. These documentation-only
acceptance/ledger additions do not alter the tested scientific/runtime source.

The independent completion auditor reviewed every numbered plan step, case-table
row and completion gate, then verified both gap additions and the corrected
prerequisite guards at `ba42e6b` on 2026-12-02: **no remaining required Phase 1
implementation/coverage gaps**. The auditor also reviewed the nine-gate matrix
and ledger reconciliation with no substantive documentation finding.

A fresh background review had caught geometry assertions being hidden by an
`AssertionError`-only scientific xfail. The final guards use `pytest.fail` for
geometry/radius and parsed header/shape/axis prerequisites, leaving only
intensity assertions under scientific xfails. The owning agent recorded
mutation checks: changed geometry/radius produced seven setup errors, while
changed header/axis/row count produced seven failures, all nonzero. Normal
counts remained 9 passed/27 xfailed for exports and 23 passed/44 xfailed for
GUI. [Export evidence](export-characterization.md) preserves the exact mutation
procedure and outcomes. This closes test-classification coverage, not the
underlying scientific defects. Root review of the focused acceptance commit
and owner final merge acceptance remain distinct from this internal audit.

## Publication and ownership boundary

Read-only GitHub inspection on 2026-12-02 confirmed the existing stack:
[inventory #15](https://github.com/mgrady3/PLEASE/pull/15),
[runtime #16](https://github.com/mgrady3/PLEASE/pull/16),
[Qt6 #17](https://github.com/mgrady3/PLEASE/pull/17), and
[fixtures #18](https://github.com/mgrady3/PLEASE/pull/18) were merged into
`codex/modernize-python`. Later [numerical #19](https://github.com/mgrady3/PLEASE/pull/19),
[GUI #20](https://github.com/mgrady3/PLEASE/pull/20) merged into their
topic-branch bases, so their merge badges alone do not prove integration into
`codex/modernize-python`. [Forward integration #26](https://github.com/mgrady3/PLEASE/pull/26)
remained open. Also open were [contracts #21](https://github.com/mgrady3/PLEASE/pull/21),
[exports #22](https://github.com/mgrady3/PLEASE/pull/22),
[readers/config #23](https://github.com/mgrady3/PLEASE/pull/23),
[baseline #24](https://github.com/mgrady3/PLEASE/pull/24), and
[zero images #25](https://github.com/mgrady3/PLEASE/pull/25).
The [machine-readable snapshot](evidence/phase-1-final/pr-snapshot.json) records
exact head/base/state values. Their targets are modernization/topic branches,
not `master`. This record
neither publishes nor merges any branch, and PR state may change afterward.

Phase 3 owns scientific calculations, precision, reader/config validation and
invalid-input handling. Phase 4 owns native dialogs, cancellation/write failures,
physical pointer/display boundaries, reload/selection/cache lifecycle and full
desktop acceptance. Phase 2 owns full performance/native platform measurements;
Phase 5 owns release notes and distribution claims. ASCII/raw-conversion
utilities and partial PEEM retain their inventory dispositions. Plan checkboxes
remain open until the owner reviews and accepts the integrated stack.
