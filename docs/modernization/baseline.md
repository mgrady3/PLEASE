# Current application baseline

Executed 2026-12-02 by the Codex baseline agent. The application and fixture
snapshot is `5914b5d3405556c94346310d345a8b3083f00301`, including the PyQt6
compatibility change at `c279b9c5fac0c758562bbabdf53f6be742160f94`.
The original integration checkout was clean at `7c385ca`; this work uses a
separate descendant branch and worktree. No scientific formulas or tracked
sample configurations were changed by the probe.

The owner requested current dependencies and no PyQt5. The historical setup
investigation was stopped; this reproducible baseline uses the current locked
environment in [runtime evidence](runtime.md). It establishes executed current
behavior, not a reconstructed 2017 environment.

## Environment and reproduction

Python 3.15.2, uv 0.13.12, PyQt6/Qt runtime 6.12.1, NumPy 2.5.5, SciPy 1.18.1,
Pillow 13.0.0, PyYAML 6.0.4, pyqtgraph 0.14.0, Pendulum 3.3.0, and Traits 7.3.0.
The host is Fedora 44 on Linux 7.3.4-200.fc44.x86_64, glibc 2.43, with an
AMD Ryzen 9 3900X (12 cores/24 threads) and 32,766,340 KiB physical memory.
Qt uses its offscreen platform; no physical display is required.

From the repository root with uv installed:

```sh
uv sync --locked
QT_QPA_PLATFORM=offscreen uv run --locked python scripts/record_baseline.py /tmp/please-baseline-new
```

The output directory must be empty or new. The probe refuses existing artifacts
to prevent stale exports from being mistaken for successful output. It writes
`baseline.json`, two screenshots, and three text exports. A JSON `status` of
`completed` and exit 0 mean both recorded workflows ran and their exports matched
the plotted values. They do not mean the plotted values are scientifically correct.

The committed evidence was produced by this exact command from `/tmp`,
demonstrating independence from the current working directory:

```sh
QT_QPA_PLATFORM=offscreen UV_CACHE_DIR=/tmp/please-uv-cache UV_PYTHON_INSTALL_DIR=/tmp/please-current-python UV_PROJECT_ENVIRONMENT=/tmp/please-current-verify-env /tmp/please-uv-bin/uv run --project /tmp/please-phase1-baseline --locked python /tmp/please-phase1-baseline/scripts/record_baseline.py /tmp/please-baseline-current-5914
```

All environment, cache, and output paths above are replaceable. The script finds
its repository from its own location and reuses portable fixture helpers. It
copies the first four lexical `.dat` filenames from each real sample into
temporary directories, writes local YAML with an absolute data path, and adjusts
Max to four frames. Temporary copies are removed on completion.
`git diff --exit-code -- TestData` remained clean. Reruns need no network after
dependency installation and never run `TestData/config_test_data.py`.

The probe supplies only external input boundaries: file-dialog return values
and deterministic mouse coordinates mapped through actual Qt image/view objects.
`Viewer.load_experiment`, worker loading, hover/selection handlers,
`processLEEDIV`, `averageLEEDIV`, `outputIV`, and worker writing execute unchanged.
This is automated offscreen evidence, not a manual desktop session. Ordinary
launcher and explicit window-close regressions are recorded in
[runtime evidence](runtime.md#pyqt6-source-compatibility-checkpoint).

## Inputs, outputs, and independent expectations

[baseline.json](evidence/current-baseline/baseline.json) records every filename,
SHA-256, shape, selection, axis, plotted value, parsed export row, console message,
timing, and peak RSS. This four-frame selection extends the two-frame fixture
manifest using the same lexical rule; all four hashes are in the execution record.
[Fixture provenance](fixtures.md) applies: original acquisition and independent
data redistribution permission remain uncertain. No new raw data is included.

| Workflow | Input and selection | Executed result |
| --- | --- | --- |
| LEEM | `20141023_01_000.dat`–`003.dat`; `(600,592,4)` unsigned 16-bit, little endian, 520-byte headers; row 100, column 100 | Loaded/displayed four frames; hover and pinned curve yielded `[490,469,495,480]` at `[-9.9,-9.8,-9.7,-9.6]` eV; [text export](evidence/current-baseline/leem-curve0.txt) matched every value. |
| LEED | `LEED_IV__000_000.dat`–`003.dat`; `(544,576,4)` unsigned 16-bit, little endian, no headers; centers `(100,100)` and `(200,200)`, radius 1 | Loaded/displayed four frames at `[20,20.5,21,21.5]` eV; extracted two curves, exported [beam 0](evidence/current-baseline/leed-curve0.txt) and [beam 1](evidence/current-baseline/leed-curve1.txt), and plotted their equal-weight average. |
| Shutdown | Both datasets loaded and all file workers finished | Closed pinned-curve and main windows, processed close events, and quit Qt; main window visibility was false afterward. |

Smoothing and normalization were disabled; no background windows were selected.
Exports have the historical `E\tI` header and four rows. Independent `csv.reader`
parsing checks every axis/intensity value exactly against the plotted curves.
Pixel expectations use direct little-endian `struct` decoding, independent of
the production reader. Known-sample header/length checks do not validate arbitrary
instrument headers or corruption.

The LEEM point agrees exactly with independent unsigned pixels. LEED remains
scientifically incorrect: the first beam's first-frame nine pixels sum to 123.
The intended inclusive mean is `123/9`, or `13.666666666666666`; both plot and
export contain `30.75`, which is `123/4`. Both beams show this 2.25 area factor on
every frame. Their displayed average `[29.625,38.25,34.25,43.0]` inherits the defect.

JSON stores independent inclusive means separately and marks both comparisons
false. Mean comparisons use relative and absolute tolerances of `1e-12`: enough
for rounding nine small integers into a floating mean and far below the area
error. Integer reads and these untransformed exports require exact equality.
Observed outputs are characterization evidence, never golden answers for
corrected tests. Correction belongs to
[Phase 3](../plans/modernization/phase-3-typed-scientific-modules.md) after review
of the scientific contract.

Current screenshots were rendered and inspected:

![Current LEEM display and hover curve](evidence/current-baseline/leem.png)

![Current LEED display and two-beam average](evidence/current-baseline/leed.png)

## Timing evidence and remaining acceptance

These single-run observations use four-frame subsets without cache flushing.
They are not performance thresholds or full-dataset measurements. Handler and
explicit event-processing times exclude human interaction and physical display
latency. RSS is the process high-water mark including libraries and prior data,
not incremental dataset memory. Window construction/render took 74.08 ms and
close took 1.00 ms.

| Operation | LEEM | LEED |
| --- | ---: | ---: |
| Load plus display | 18.64 ms | 20.67 ms |
| Hover handler | 1.06 ms | Not applicable |
| Point selection / two-beam extraction | 2.16 ms | 1.43 ms |
| Two-beam averaging | Not applicable | 0.90 ms |
| Export plus completion events | 14.40 ms | 5.36 ms |
| Process peak RSS | 123,400 KiB | 132,540 KiB |

The inherited current test selection ran with 68 passed and two strict
image-precision expected failures. Neither expected failure became a pass in this
change. The probe and its Ruff check passed independently.

| Follow-up recorded 2026-12-02 | Owner and effect on claims |
| --- | --- |
| Measure all 300 LEEM and 260 LEED frames: cold/warm load, peak memory, repeated hover, regions, averages, export, and shutdown; retain frame/setting identities and distributions. | Phase 2 measurement task, before Phase 4 sets budgets. Four-frame timings cannot establish production responsiveness or memory acceptance. |
| Exercise physical pointers, file-dialog navigation, focus, cancellation, background windows, transforms, time-series files, and full-dataset shutdown. | Phase 4 desktop acceptance. Supplied inputs do not establish these manual workflows. |
| Install and run native Windows x86_64 and macOS ARM64 workflows; arrange hands-on macOS access. | Phase 2/4 platform owners. No equivalent platform acceptance is claimed. |
| Correct inclusive-region denominators and verify independently expected outputs. | Phase 3 scientific owner. Successful plot/export agreement cannot establish correct means. |

There is no startup blocker for this bounded Linux/PyQt6 baseline. Full release,
performance, scientific, and manual desktop acceptance remain open.
