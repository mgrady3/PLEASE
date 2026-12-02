import pytest
import yaml

from source.experiment import Experiment
from tests.fixtures.configuration import gui_writer_settings
from tests.fixtures.synthetic import experiment_settings, write_experiment


@pytest.mark.parametrize(
    "section,key,value",
    [
        (None, "Time Series", "false"),
        (None, "Time Series", 1),
        (None, "Time Step", 0),
        (None, "Time Step", "quarter"),
        (None, "Type", "UNKNOWN"),
        (None, "Data Type", "Unknown"),
        (None, "File Format", ".unknown"),
        (None, "Bit Size", 12),
        (None, "Byte Order", "M"),
        ("Image Parameters", "Height", 0),
        ("Image Parameters", "Width", -1),
        ("Image Parameters", "Width", "four"),
        ("Image Parameters", "Height", True),
        ("Energy Parameters", "Step", 0),
        ("Energy Parameters", "Step", -0.1),
        ("Energy Parameters", "Min", float("nan")),
    ],
)
@pytest.mark.xfail(strict=True, raises=pytest.fail.Exception, reason="CFG-002: configuration values are not validated")
def test_configuration_rejects_invalid_settings(tmp_path, section, key, value):
    settings = experiment_settings(tmp_path)
    settings["Experiment"]["Time Series"] = key == "Time Step"
    target = settings["Experiment"] if section is None else settings["Experiment"][section]
    target[key] = value
    config = write_experiment(tmp_path / "invalid.yaml", settings)

    with pytest.raises((ValueError, TypeError)):
        Experiment().fromFile(str(config))


@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="CFG-002: missing image Bit Size prevents dimension loading"
)
def test_image_configuration_loads_without_raw_only_settings(tmp_path):
    settings = experiment_settings(tmp_path)
    settings["Experiment"]["Data Type"] = "Image"
    settings["Experiment"]["File Format"] = ".png"
    del settings["Experiment"]["Byte Order"]
    del settings["Experiment"]["Bit Size"]
    config = write_experiment(tmp_path / "image.yaml", settings)
    experiment = Experiment()

    experiment.fromFile(str(config))

    assert (experiment.imh, experiment.imw) == (3, 4)


@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="CFG-002: invalid reload partially replaces prior settings"
)
def test_invalid_reload_does_not_partially_replace_settings(tmp_path):
    settings = experiment_settings(tmp_path)
    config = write_experiment(tmp_path / "Experiment.yaml", settings)
    experiment = Experiment()
    experiment.fromFile(str(config))
    settings["Experiment"]["Name"] = "replacement"
    del settings["Experiment"]["Bit Size"]
    write_experiment(config, settings)

    try:
        experiment.fromFile(str(config))
    except (ValueError, TypeError):
        pass

    assert experiment.name == "synthetic"


@pytest.mark.xfail(
    strict=True, raises=AssertionError, reason="CFG-002: time configurations still require energy settings"
)
def test_time_configuration_does_not_require_an_energy_range(tmp_path):
    settings = experiment_settings(tmp_path)
    settings["Experiment"]["Time Series"] = True
    settings["Experiment"]["Time Step"] = 0.25
    del settings["Experiment"]["Energy Parameters"]
    config = write_experiment(tmp_path / "time.yaml", settings)
    experiment = Experiment()

    experiment.fromFile(str(config))

    assert (experiment.time, experiment.time_step) == (True, 0.25)


@pytest.mark.xfail(
    strict=True, raises=yaml.parser.ParserError, reason="CFG-002: writer does not escape quotes in paths"
)
def test_configuration_writer_escapes_quoted_paths(tmp_path):
    directory = tmp_path / 'a "quoted" directory'
    directory.mkdir()
    Experiment.toFile(gui_writer_settings(directory))

    parsed = yaml.safe_load((directory / "Experiment.yaml").read_text(encoding="utf-8"))
    assert parsed["Experiment"]["Data Path"] == str(directory)
