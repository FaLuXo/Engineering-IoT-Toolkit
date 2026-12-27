
# Engineering IoT Toolkit

An open-source Python toolkit for engineering calculations, sensor calibration and IoT data processing.

## Project Overview

Engineering IoT Toolkit provides lightweight and reusable utilities designed for engineering students, developers and electronics enthusiasts.

The project focuses on practical tools for processing sensor measurements and supporting embedded systems development.

## Features

### Sensor Calibration
- Linear conversion of raw sensor readings into engineering units.
- Configurable input and output ranges.
- Validation of calibration parameters.

### Sensor Data Processing
- Moving average filtering.
- Reduction of measurement noise.
- Lightweight processing without external dependencies.

## Installation

Clone the repository:

```bash
git clone https://github.com/FaLuXo/Engineering-IoT-Toolkit.git
cd Engineering-IoT-Toolkit
```

Install the package:

```bash
python -m pip install -e .
```

## Usage

### Linear Sensor Calibration

```python
from engineering_iot.sensors import linear_calibration

temperature = linear_calibration(
    raw_value=512,
    raw_min=0,
    raw_max=1023,
    engineering_min=0,
    engineering_max=100
)

print(temperature)
```

### Moving Average Filter

```python
from engineering_iot.sensors import moving_average

readings = [20, 22, 21, 25, 23]

filtered = moving_average(readings, window=3)

print(filtered)
```

## Running Tests

Run the automated unit tests:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions automatically runs tests when changes are pushed to the main branch or submitted through pull requests.

## Project Structure

```text
Engineering-IoT-Toolkit/
├── src/
│   └── engineering_iot/
│       └── sensors.py
├── tests/
│   └── test_sensors.py
├── .github/
│   └── workflows/
│       └── tests.yml
├── README.md
├── LICENSE
└── pyproject.toml
```

## Technologies

- Python 3.10+
- Git and GitHub
- GitHub Actions
- Unit Testing

## License

This project is licensed under the MIT License.

## Author

Developed and maintained by FaLuXo.

Contributions, suggestions and improvements are welcome!
