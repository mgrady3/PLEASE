import importlib.util

import pytest

from tests.fixtures.synthetic import REPOSITORY_ROOT


@pytest.fixture(scope="session")
def application():
    with pytest.MonkeyPatch.context() as environment:
        environment.setenv("QT_QPA_PLATFORM", "offscreen")
        from PyQt6.QtWidgets import QApplication

        application = QApplication.instance() or QApplication([])
        yield application
        application.quit()


@pytest.fixture
def viewer(application, monkeypatch):
    monkeypatch.syspath_prepend(str(REPOSITORY_ROOT / "source"))
    spec = importlib.util.spec_from_file_location("legacy_gui", REPOSITORY_ROOT / "source" / "please.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    widget = module.Viewer()
    application.processEvents()
    yield widget
    for thread in widget.threads:
        if not thread.wait(5000):
            pytest.fail("Output worker did not finish")
    widget.staticLEEMplot.close()
    widget.close()
    widget.deleteLater()
    application.processEvents()
