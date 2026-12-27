# Engineering IoT Toolkit

A lightweight, open-source Python toolkit for practical engineering calculations, sensor calibration and IoT data processing.

The project is designed for engineering students, makers and developers who need small, reusable utilities without additional runtime dependencies.

## Features

### Sensor calibration and signal processing
- Linear mapping of raw sensor readings to engineering units.
- Moving-average filtering for measurement series.
- Input validation for calibration ranges and filter windows.

### Temperature conversions
- Celsius and Fahrenheit conversions.
- Celsius and Kelvin conversions.
- Validation against temperatures below absolute zero.

### Engineering unit conversions
- Pressure: Pa, kPa, bar and psi.
- Power: W, kW and hp.
- Length: mm, cm, m and inch.
- Mass: g, kg and lb.
- Unsupported units raise a `ValueError`.

## Engineering case studies

The `projects/` directory contains three standalone, documented engineering studies:

1. [Structural beam calculator](projects/structural_beam/README.md) — support reactions, maximum bending moment and elastic deflection for a simply supported beam under a full-span uniformly distributed load.
2. [Thermal box model](projects/thermal_box/README.md) — a first-order transient thermal model related to insulated-box experiments.
3. [Concrete slab estimator](projects/construction_estimator/README.md) — concrete volume, waste allowance and material-cost estimation.

These case studies are educational pre-design tools. Their assumptions and limitations are documented; they are not certified design software and must not replace applicable codes or engineering review.

## Installation

Clone the repository and install it in editable mode:

```bash
git clone https://github.com/FaLuXo/Engineering-IoT-Toolkit.git
cd Engineering-IoT-Toolkit
python -m pip install -e .
```

Python 3.10 or newer is required.

## Usage examples

### Calibrate a sensor reading

Map a raw reading from a 0–1023 range to a 0–100 engineering range:

```python
from engineering_iot.sensors import linear_calibration

temperature = linear_calibration(
    raw_value=512,
    raw_min=0,
    raw_max=1023,
    engineering_min=0,
    engineering_max=100,
)
print(temperature)
```

### Smooth sensor measurements

```python
from engineering_iot.sensors import moving_average

readings = [20, 22, 21, 25, 23]
filtered = moving_average(readings, window=3)
print(filtered)
```

### Convert temperature

```python
from engineering_iot.temperature import celsius_to_fahrenheit, celsius_to_kelvin

print(celsius_to_fahrenheit(25))  # 77.0
print(celsius_to_kelvin(25))      # 298.15
```

### Convert engineering units

```python
from engineering_iot.conversions import (
    convert_pressure,
    convert_power,
    convert_length,
    convert_mass,
)

print(convert_pressure(1, "bar", "pa"))    # 100000.0
print(convert_power(1, "kw", "w"))          # 1000.0
print(convert_length(1, "inch", "mm"))      # 25.4
print(convert_mass(1, "kg", "g"))           # 1000.0
```

Unit names are case-insensitive. The source and destination units must belong to the same conversion category.

## Running tests

Run the unit test suite from the repository root:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs this command automatically on pushes to `main` and on pull requests targeting `main`.

## Project structure

```text
Engineering-IoT-Toolkit/
├── .github/workflows/tests.yml
├── projects/
│   ├── structural_beam/
│   ├── thermal_box/
│   ├── construction_estimator/
│   └── README.md
├── src/engineering_iot/
├── tests/
│   ├── test_sensors.py
│   ├── test_temperature.py
│   ├── test_conversions.py
│   └── test_engineering_projects.py
├── LICENSE
├── README.md
└── pyproject.toml
```

## Dependencies

The core toolkit and case studies use the Python standard library at runtime.

## Contributing

Bug reports, documentation improvements and focused contributions are welcome. Please include tests for new functionality and run the test suite before submitting a pull request.

## License

This project is distributed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Author

Developed and maintained by FaLuXo.
