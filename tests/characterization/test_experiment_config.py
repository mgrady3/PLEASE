import pytest
import yaml

from source.experiment import Experiment
from tests.fixtures.configuration import gui_writer_settings
from tests.fixtures.synthetic import experiment_settings, write_experiment


def test_legacy_config_defaults_to_energy_when_time_keys_are_omitted(tmp_path):
    config = write_experiment(tmp_path / "Experiment.yaml", experiment_settings(tmp_path))
    experiment = Experiment()

    experiment.fromFile(str(config))

    assert experiment.time is False
    assert experiment.time_step == 1.0


@pytest.mark.parametrize("time_step", [None, 0.25])
def test_time_config_uses_declared_step_or_legacy_default(tmp_path, time_step):
    settings = experiment_settings(tmp_path)
    settings["Experiment"]["Time Series"] = True
    if time_step is not None:
        settings["Experiment"]["Time Step"] = time_step
    config = write_experiment(tmp_path / "Experiment.yaml", settings)
    experiment = Experiment()

    experiment.fromFile(str(config))

    assert experiment.time is True
    assert experiment.time_step == (1.0 if time_step is None else time_step)


def test_image_config_does_not_require_byte_order(tmp_path):
    settings = experiment_settings(tmp_path)
    settings["Experiment"]["Data Type"] = "Image"
    settings["Experiment"]["File Format"] = ".png"
    del settings["Experiment"]["Byte Order"]
    config = write_experiment(tmp_path / "Experiment.yaml", settings)
    experiment = Experiment()

    experiment.fromFile(str(config))

    assert experiment.data_type == "Image"
    assert (experiment.imh, experiment.imw) == (3, 4)


def test_config_rejects_unsafe_yaml_tags(tmp_path):
    config = tmp_path / "unsafe.yaml"
    config.write_text("!!python/tuple [1, 2]\n", encoding="utf-8")

    with pytest.raises(yaml.constructor.ConstructorError):
        Experiment().fromFile(str(config))


def test_config_reports_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        Experiment().fromFile(str(tmp_path / "missing.yaml"))


@pytest.mark.parametrize("contents", ["", "null\n", "[]\n", "Experiment: null\n"])
def test_empty_or_nonmapping_config_currently_raises_type_error(tmp_path, contents):
    config = tmp_path / "invalid.yaml"
    config.write_text(contents, encoding="utf-8")

    with pytest.raises(TypeError):
        Experiment().fromFile(str(config))


def test_gui_generated_configuration_round_trips(tmp_path):
    Experiment.toFile(gui_writer_settings(tmp_path))
    experiment = Experiment()

    experiment.fromFile(str(tmp_path / "Experiment.yaml"))

    assert (experiment.exp_type, experiment.path, experiment.data_type) == ("LEEM", str(tmp_path), "Raw")
    assert (experiment.imh, experiment.imw, experiment.bit, experiment.byte_order) == (3, 4, 16, "L")
    assert (experiment.mine, experiment.maxe, experiment.stepe) == (-0.1, 0.2, 0.1)
    assert (experiment.time, experiment.time_step) == (True, 0.25)
