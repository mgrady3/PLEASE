"""Drive real analysis widgets using synthetic data and mouse inputs."""

from types import SimpleNamespace

from PyQt6 import QtCore, QtWidgets

from tests.fixtures.synthetic import asymmetric_stack


def load_stack(viewer, kind="LEEM", data=None, *, time=False, minimum=-0.1, step=0.1, maximum=None):
    if data is None:
        data = asymmetric_stack()
    if maximum is None:
        maximum = minimum + (data.shape[2] - 1) * step
    viewer.exp = SimpleNamespace(mine=minimum, maxe=maximum, stepe=step, time_step=0.25, exp_type=kind)
    setattr(viewer, f"{kind}_tab_active_exp", viewer.exp)
    setattr(viewer, f"current{kind}Time", time)
    viewer.tabs.setCurrentIndex(0 if kind == "LEEM" else 1)
    getattr(viewer, f"retrieve_{kind}_data")(data)
    getattr(viewer, f"update_{kind}_img_after_load")()
    QtWidgets.QApplication.processEvents()


def mouse_event(viewer, kind, row, column):
    data = viewer.leemdat if kind == "LEEM" else viewer.leeddat
    image = viewer.LEEMimage if kind == "LEEM" else viewer.LEEDimage
    local = QtCore.QPointF(column + 0.25, data.dat3d.shape[0] - 1 - row + 0.25)
    scene = image.mapToScene(local)
    return SimpleNamespace(
        currentItem=image,
        button=lambda: QtCore.Qt.MouseButton.LeftButton,
        pos=lambda: scene,
        scenePos=lambda: scene,
    )


def hover(viewer, row, column):
    viewer.handleLEEMMouseMoved(mouse_event(viewer, "LEEM", row, column).scenePos())


def last_curve(plot):
    return plot.getPlotItem().listDataItems()[-1].getData()


def select_beam(viewer, row, column, radius=1):
    viewer.boxrad = radius
    viewer.handleLEEDClick(mouse_event(viewer, "LEED", row, column))
