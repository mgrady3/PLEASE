import importlib

import pytest

from tests.fixtures.synthetic import REPOSITORY_ROOT


@pytest.fixture
def legacy_functions(monkeypatch):
    monkeypatch.syspath_prepend(str(REPOSITORY_ROOT / "source"))
    return importlib.import_module("LEEMFUNCTIONS")


@pytest.fixture
def text_worker(monkeypatch):
    monkeypatch.syspath_prepend(str(REPOSITORY_ROOT / "source"))
    return importlib.import_module("qthreads").WorkerThread
