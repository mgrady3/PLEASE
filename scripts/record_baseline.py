"""Record a bounded offscreen baseline using portable subsets of repository samples."""

import argparse
import csv
import hashlib
import json
import logging
import math
import platform
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import yaml
from PyQt6 import QtCore, QtWidgets

logger = logging.getLogger(__name__)


def _peak_rss_kib() -> int | None:
    if sys.platform != "linux":
        return None
    import resource

    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def _pixel(frame: bytes, header: int, width: int, row: int, column: int) -> int:
    return struct.unpack_from("<H", frame, header + 2 * (row * width + column))[0]


def main() -> int:
    """Record current GUI observations and write the evidence to a chosen directory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output", type=Path, help="Directory for JSON, screenshots, and text exports"
    )
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        parser.error("Choose an empty output directory to exclude stale evidence")
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    from tests.fixtures.synthetic import copy_sample_subset, sample_manifest

    sys.path.insert(0, str(root / "source"))
    from please import MainWindow

    samples = sample_manifest()["samples"]

    revision = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True
    ).strip()
    report = {
        "source_revision": revision,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "qt": QtCore.qVersion(),
        "pyqt": QtCore.PYQT_VERSION_STR,
        "qt_platform": "offscreen",
        "settings": {"smoothing": False, "normalization": False, "frame_count": 4},
        "workflows": {},
    }
    QtCore.QCoreApplication.setAttribute(
        QtCore.Qt.ApplicationAttribute.AA_DontUseNativeDialogs
    )
    app = QtWidgets.QApplication([])
    if app.platformName() != "offscreen":
        raise RuntimeError(
            "Run with QT_QPA_PLATFORM=offscreen for comparable baseline evidence"
        )
    started = time.perf_counter()
    window = MainWindow(v="1.0.0")
    window.showMaximized()
    app.processEvents()
    report["window_construct_render_seconds"] = time.perf_counter() - started
    viewer = window.viewer
    try:
        with tempfile.TemporaryDirectory(prefix="please-baseline-") as temporary:
            for kind in ("LEEM", "LEED"):
                sample = next(
                    item for item in samples if item["id"] == f"actual-{kind.lower()}"
                )
                frames = sorted((root / sample["data_directory"]).glob("*.dat"))[:4]
                if len(frames) != 4:
                    raise ValueError(f"Expected four available {kind} sample frames")
                destination = Path(temporary) / kind
                subset = {
                    **sample,
                    "selected_frames": [{"filename": frame.name} for frame in frames],
                }
                local_config = copy_sample_subset(subset, destination)
                config = yaml.safe_load(local_config.read_text())
                settings = config["Experiment"]
                energy = settings["Energy Parameters"]
                height = settings["Image Parameters"]["Height"]
                width = settings["Image Parameters"]["Width"]
                header = sample["selected_frames"][0]["inferred_header_bytes"]
                manifest = []
                payloads = []
                for frame in frames:
                    raw = frame.read_bytes()
                    if len(raw) != header + height * width * 2:
                        raise ValueError(
                            f"Unexpected length for known sample {frame.name}"
                        )
                    payloads.append(raw)
                    manifest.append(
                        {"file": frame.name, "sha256": hashlib.sha256(raw).hexdigest()}
                    )
                record = {
                    "frames": manifest,
                    "shape": [height, width, 4],
                    "energy": energy,
                    "dtype": "unsigned 16-bit",
                    "byte_order": "L",
                    "header_bytes": header,
                }
                report["workflows"][kind] = record
                started = time.perf_counter()
                with patch.object(
                    QtWidgets.QFileDialog,
                    "getOpenFileName",
                    return_value=(str(local_config), ""),
                ):
                    viewer.load_experiment()
                if not viewer.thread.wait(10000):
                    raise TimeoutError(
                        f"{kind} import did not finish within 10 seconds"
                    )
                app.processEvents()
                if not getattr(viewer, f"hasdisplayed{kind}data"):
                    raise RuntimeError(f"{kind} import did not display data")
                record["load_display_seconds"] = time.perf_counter() - started
                data = viewer.leemdat if kind == "LEEM" else viewer.leeddat
                record["actual_shape"] = list(data.dat3d.shape)
                record["axis"] = data.elist
                if record["actual_shape"] != record["shape"] or len(data.elist) != 4:
                    raise RuntimeError(
                        f"{kind} loaded shape or axis count is incorrect"
                    )
                if kind == "LEEM":
                    row, column = 100, 100
                    scene_pos = viewer.LEEMimage.mapToScene(
                        QtCore.QPointF(column + 0.25, height - row - 0.75)
                    )
                    started = time.perf_counter()
                    viewer.handleLEEMMouseMoved(scene_pos)
                    record["hover_handler_seconds"] = time.perf_counter() - started
                    event = SimpleNamespace(
                        button=lambda: QtCore.Qt.MouseButton.LeftButton,
                        currentItem=viewer.LEEMimage,
                        pos=lambda position=scene_pos: position,
                    )
                    started = time.perf_counter()
                    viewer.handleLEEMClick(event)
                    record["point_selection_seconds"] = time.perf_counter() - started
                    record["selections_xy"] = viewer.LEEMselections
                    record["independent_point"] = [
                        _pixel(raw, header, width, row, column) for raw in payloads
                    ]
                    plots = viewer.staticLEEMplot.listDataItems()
                else:
                    viewer.LEED_rect_setting_entry.setText("2")
                    viewer.apply_LEED_window_size()
                    viewbox = viewer.LEEDimagewidget.getPlotItem().getViewBox()
                    for row, column in ((100, 100), (200, 200)):
                        scene_pos = viewbox.mapViewToScene(
                            QtCore.QPointF(column + 0.25, height - row - 0.75)
                        )
                        event = SimpleNamespace(
                            button=lambda: QtCore.Qt.MouseButton.LeftButton,
                            currentItem=viewbox,
                            pos=lambda position=scene_pos: position,
                            scenePos=lambda position=scene_pos: position,
                        )
                        viewer.handleLEEDClick(event)
                    record["selections_xy"] = viewer.LEEDclickpos
                    record["radius"] = viewer.boxrad
                    started = time.perf_counter()
                    viewer.processLEEDIV()
                    record["beam_extraction_seconds"] = time.perf_counter() - started
                    plots = viewer.LEEDivplotwidget.listDataItems()
                    record["independent_inclusive_means"] = [
                        [
                            sum(
                                _pixel(raw, header, width, r, c)
                                for r in range(row - 1, row + 2)
                                for c in range(column - 1, column + 2)
                            )
                            / 9
                            for raw in payloads
                        ]
                        for row, column in ((100, 100), (200, 200))
                    ]
                record["plotted_curves"] = [
                    {"axis": plot.xData.tolist(), "intensity": plot.yData.tolist()}
                    for plot in plots
                ]
                if (
                    kind == "LEEM"
                    and record["plotted_curves"][0]["intensity"]
                    != record["independent_point"]
                ):
                    raise RuntimeError(
                        "LEEM point curve disagrees with independently decoded pixels"
                    )
                started = time.perf_counter()
                with (
                    patch.object(
                        QtWidgets.QFileDialog,
                        "getExistingDirectory",
                        return_value=str(output),
                    ),
                    patch.object(
                        QtWidgets.QFileDialog,
                        "getSaveFileName",
                        return_value=(str(output / f"{kind.lower()}-curve"), ""),
                    ),
                ):
                    viewer.outputIV(datatype=kind)
                for worker in viewer.threads:
                    if not worker.wait(10000):
                        raise TimeoutError(
                            f"{kind} export did not finish within 10 seconds"
                        )
                app.processEvents()
                record["export_seconds"] = time.perf_counter() - started
                exports = []
                for path in sorted(output.glob(f"{kind.lower()}-curve*.txt")):
                    with path.open(newline="") as stream:
                        reader = csv.reader(stream, delimiter="\t")
                        heading = next(reader)
                        rows = [[float(value) for value in row] for row in reader]
                    exports.append({"file": path.name, "header": heading, "rows": rows})
                record["exports"] = exports
                if len(exports) != len(plots) or any(
                    len(item["rows"]) != 4 for item in exports
                ):
                    raise RuntimeError(
                        f"{kind} export count did not match the plotted selections"
                    )
                for exported, curve in zip(
                    exports, record["plotted_curves"], strict=True
                ):
                    expected_rows = [
                        list(pair)
                        for pair in zip(curve["axis"], curve["intensity"], strict=True)
                    ]
                    if (
                        exported["header"] != ["E", "I"]
                        or exported["rows"] != expected_rows
                    ):
                        raise RuntimeError(
                            f"{kind} exported values disagree with the plotted curve"
                        )
                if kind == "LEED":
                    record["matches_independent_inclusive_means"] = [
                        all(
                            math.isclose(actual, target, rel_tol=1e-12, abs_tol=1e-12)
                            for actual, target in zip(
                                curve["intensity"], expected, strict=True
                            )
                        )
                        for curve, expected in zip(
                            record["plotted_curves"],
                            record["independent_inclusive_means"],
                            strict=True,
                        )
                    ]
                    started = time.perf_counter()
                    viewer.averageLEEDIV()
                    record["beam_average_seconds"] = time.perf_counter() - started
                    record["plotted_average"] = viewer.LEEDAverageIV
                app.processEvents()
                if not window.grab().save(str(output / f"{kind.lower()}.png")):
                    raise RuntimeError("Could not save screenshot")
                record["process_peak_rss_kib"] = _peak_rss_kib()
        report["status"] = "completed"
    except Exception as error:
        logger.exception("Baseline probe failed")
        report["status"] = "blocked"
        report["error"] = f"{type(error).__name__}: {error}"
    finally:
        report["console"] = window.console.textedit.toPlainText()
        started = time.perf_counter()
        viewer.staticLEEMplot.close()
        window.close()
        app.processEvents()
        app.quit()
        report["window_close_seconds"] = time.perf_counter() - started
        report["window_visible_after_close"] = window.isVisible()
        (output / "baseline.json").write_text(json.dumps(report, indent=2) + "\n")
        print(
            json.dumps({"status": report["status"], "evidence": str(output)}),
            file=sys.__stdout__,
            flush=True,
        )
    return 0 if report["status"] == "completed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
