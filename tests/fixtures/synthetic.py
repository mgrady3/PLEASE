import json
import shutil
import struct
from pathlib import Path

import numpy as np
import yaml
from PIL import Image


PIXELS_16 = [[0, 1, 255], [256, 4096, 65535]]
PIXELS_8 = [[0, 1, 2], [127, 254, 255]]
REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


def asymmetric_stack():
    return np.array(
        [[[100 * frame + 10 * row + column for frame in range(4)]
          for column in range(4)] for row in range(3)],
        dtype=np.uint16,
    )


def write_raw(path, pixels, *, bits=16, byteorder="L", header=b""):
    values = [int(value) for row in pixels for value in row]
    prefix = {"L": "<", "B": ">"}[byteorder]
    code = {8: "B", 16: "H"}[bits]
    path.write_bytes(header + struct.pack(prefix + code * len(values), *values))
    return path


def write_image(path, pixels, *, bits=16):
    Image.fromarray(np.array(pixels, dtype={8: np.uint8, 16: np.uint16}[bits])).save(path)
    return path


def experiment_settings(data_path, *, kind="LEEM", height=3, width=4, frames=4):
    return {
        "Experiment": {
            "Type": kind,
            "Name": "synthetic",
            "Data Type": "Raw",
            "File Format": ".dat",
            "Image Parameters": {"Height": height, "Width": width},
            "Energy Parameters": {"Min": -0.1, "Max": -0.1 + (frames - 1) * 0.1, "Step": 0.1},
            "Data Path": str(data_path.resolve()),
            "Bit Size": 16,
            "Byte Order": "L",
        }
    }


def write_experiment(path, settings):
    path.write_text(yaml.safe_dump(settings), encoding="utf-8")
    return path


def sample_manifest():
    return json.loads((Path(__file__).parent / "repository-samples.json").read_text(encoding="utf-8"))


def copy_sample_subset(sample, destination):
    destination.mkdir()
    for frame in sample["selected_frames"]:
        source = REPOSITORY_ROOT / sample["data_directory"] / frame["filename"]
        shutil.copyfile(source, destination / source.name)
    source_yaml = REPOSITORY_ROOT / sample["configuration"]
    settings = yaml.safe_load(source_yaml.read_text(encoding="utf-8"))
    experiment = settings["Experiment"]
    experiment["Data Path"] = str(destination.resolve())
    energy = experiment["Energy Parameters"]
    energy["Max"] = energy["Min"] + (len(sample["selected_frames"]) - 1) * energy["Step"]
    return write_experiment(destination / "Experiment.yaml", settings)
