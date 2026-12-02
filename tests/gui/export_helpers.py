"""Export through real workers and parse the resulting text files."""

import csv

import pytest
from PyQt6 import QtWidgets


def export_curves(viewer, monkeypatch, directory, kind, stem="curve"):
    monkeypatch.setattr(QtWidgets.QFileDialog, "getExistingDirectory", lambda *args, **kwargs: str(directory))
    monkeypatch.setattr(QtWidgets.QFileDialog, "getSaveFileName", lambda *args, **kwargs: (str(directory / stem), ""))
    viewer.outputIV(datatype=kind)
    for thread in viewer.threads:
        if not thread.wait(5000):
            pytest.fail("Output worker did not finish")
    QtWidgets.QApplication.processEvents()


def read_curve(path):
    with path.open(newline="") as stream:
        rows = list(csv.reader(stream, delimiter="\t"))
    return rows[0], [[float(value) for value in row] for row in rows[1:]]
