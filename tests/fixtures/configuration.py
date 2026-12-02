def gui_writer_settings(data_path):
    return {
        "File Name": "Experiment.yaml", "Data Path": str(data_path),
        "Experiment Type": "LEEM", "Data Type": "Raw", "File Format": ".dat",
        "Time Series": True, "Time Step": 0.25,
        "Image Height": 3, "Image Width": 4,
        "Minimum Energy": -0.1, "Maximum Energy": 0.2, "Energy Step Size": 0.1,
        "Bit Depth": 16, "Byte Order": "L",
    }
