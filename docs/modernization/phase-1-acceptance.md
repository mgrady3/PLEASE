# Phase 1 requirement acceptance mapping

Reconciled 2026-12-02. This is an evidence index, not a completion declaration.
The source/test branches have separate recorded runs; final combined integration
and independent standards/specification reviews remain pending. Companion files
linked here must land together before this mapping can be accepted.

The owner approved corrected scientific defaults with explained before/after
release notes, not algorithm changes during Phase 1. The owner also required
current dependencies and no PyQt5. The current PyQt6 baseline therefore replaces
the planned historical-environment attempt; it is not historical acceptance.

| Phase 1 requirement / completion gate | Evidence and disposition | Remaining acceptance / owner |
| --- | --- | --- |
| Workflow inventory | [Inventory](workflow-inventory.md) covers loading, LEEM/LEED, transforms, axes, output and peripheral dispositions. [Ledger](known-defects.md) reconciles executable evidence. | Independent coverage/specification review; Phase 1 integration owner. |
| Isolated baseline | [Baseline](baseline.md) at `49cbd546aac577f9fc8d85f6b9fb1157c602b9b8` records current environment, four-frame LEEM/LEED imports, extraction, exports, screenshots and shutdown. | Hands-on native desktop and other platforms remain Phase 2/4 work, not a Phase 1 pass claim. |
| Portable fixtures | [Fixtures](fixtures.md) and deterministic temporary generators; baseline executed from `/tmp`, copied sample subsets with local YAML, and recorded clean tracked `TestData`. | Confirm fixture manifest and relocation evidence in combined integration review; acquisition/redistribution uncertainty stays disclosed. |
| Executable characterization | [Reader/config](reader-config-checks.md), [numerical](numerical-checks.md), [GUI](gui-characterization.md) and [export](export-characterization.md) records report passing cases and narrow strict xfails without skips. | Run the complete merged selection once; branch counts overlap and cannot establish the final total. Phase 1 integration owner. |
| Scientific contract | [Contract](scientific-contract.md) settles coordinates, axes, precision, reductions, line direction, transforms, time and text output; unverified scope has phase owners. | Independent scientific/specification review before output-changing work; Phase 3 implementation must satisfy intended answers. |
| Compatibility and tolerances | Owner approved corrected defaults on 2026-12-02. Contract records exact integer/order checks, justified floating tolerances and independent examples. | Review contract/tolerance rationale; every Phase 3 correction needs reproduced before/after results and Phase 5 release notes. No speculative historical mode. |
| Defect ledger | [Ledger](known-defects.md) identifies exact nodes, intended/observed outcomes, source revisions and owners; unexecuted claims remain explicit. | Review all reproduced IDs and remaining static claims; no algorithm repairs in this phase. |
| Performance baseline | Four-frame timings, RSS and hardware are recorded in [baseline](baseline.md). Dated 2026-12-02 full 300/260-frame follow-up is assigned to Phase 2. | Full data, cold/warm and repeated measurements before Phase 4 budgets; bounded timings are not release thresholds. |
| Contributor commands | Runtime, fixture and test branches update `AGENTS.md` and `CONTRIBUTING.md` alongside runnable setup/checks. | Verify merged instructions against actual locked setup, complete test collection and CI prerequisites; Phase 1 integration owner. |

## Review and integration gates still open

- Integrate the companion evidence/tests and current-runtime prerequisite without
  changing scientific algorithms; confirm all document links resolve there.
- Run the combined characterization, scientific, GUI and retained reader/model
  suites in the locked current environment. Record exact revision, command,
  totals and any remaining blockers; do not copy a branch checkpoint total.
- Complete independent standards and specification reviews and resolve findings.
  The plan's checkboxes remain open until these gates establish acceptance.

## Explicitly deferred acceptance

Phase 3 owns corrected scientific calculations, image precision, structured
reader/config validation and invalid-input handling. Phase 4 owns native dialog
behavior, cancellation/write failures, physical pointer/display boundaries,
reload/selection/cache lifecycle and full desktop acceptance. Phase 2 owns full
performance measurements and native platform runtime checks; Phase 5 owns final
release notes and distribution claims. ASCII/raw-conversion utilities and the
partial PEEM path retain their inventory dispositions, not new feature promises.
