import os
from pathlib import Path
import struct
import subprocess
import sys

import pytest
import yaml


SOURCE = Path(__file__).resolve().parents[2] / "source"


def run_source(code, *arguments):
    result = subprocess.run(
        [sys.executable, "-c", code, *map(str, arguments)],
        cwd=SOURCE,
        env={**os.environ, "QT_QPA_PLATFORM": "offscreen"},
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_qt6_window_constructs_and_closes():
    run_source(
        """
from PyQt6 import QtCore, QtWidgets
from please import MainWindow

app = QtWidgets.QApplication([])
window = MainWindow(v="1.0.0")
window.show()
app.processEvents()
assert window.isVisible()
assert window.viewer.tabs.count() == 3
QtCore.QTimer.singleShot(100, lambda: app.activeModalWidget().reject())
window.viewer.load_experiment()
window.close()
app.processEvents()
assert not window.isVisible()
app.quit()
"""
    )


@pytest.mark.parametrize("kind", ["LEEM", "LEED"])
def test_plain_experiment_yaml_keeps_legacy_defaults(tmp_path, kind):
    sample = SOURCE.parent / "TestData" / "ActualDatasets" / kind / "Experiment.yaml"
    settings = yaml.safe_load(sample.read_text())
    settings["Experiment"]["Data Path"] = str(tmp_path)
    config = tmp_path / "Experiment.yaml"
    config.write_text(yaml.safe_dump(settings))
    run_source(
        """
import sys
from experiment import Experiment

experiment = Experiment()
experiment.fromFile(sys.argv[1])
assert experiment.exp_type == sys.argv[2]
assert experiment.path == sys.argv[3]
assert experiment.time is False
assert experiment.time_step == 1.0
assert experiment.bit == 16
assert experiment.byte_order == "L"
""",
        config,
        kind,
        tmp_path,
    )


def test_yaml_python_tags_are_rejected(tmp_path):
    config = tmp_path / "unsupported.yaml"
    config.write_text("!!python/tuple [1, 2]\n")
    run_source(
        """
import sys
import yaml
from experiment import Experiment

try:
    Experiment().fromFile(sys.argv[1])
except yaml.constructor.ConstructorError:
    pass
else:
    raise AssertionError("Python-specific YAML tags must be rejected")
""",
        config,
    )


def test_binary_reader_preserves_unsigned_values(tmp_path):
    values = [0, 1, 255, 256, 4096, 65535]
    (tmp_path / "frame.dat").write_bytes(b"header" + struct.pack(">6H", *values))
    run_source(
        """
import sys
import numpy as np
from LEEMFUNCTIONS import process_LEEM_Data

stack = process_LEEM_Data(sys.argv[1], ht=2, wd=3, bits=16, byte="B")
np.testing.assert_array_equal(stack[:, :, 0], [[0, 1, 255], [256, 4096, 65535]])
assert stack.dtype.kind == "u"
assert stack.dtype.itemsize == 2
assert stack.flags.writeable
""",
        tmp_path,
    )
