# Engineering IoT Toolkit

[![Python Tests](https://github.com/FaLuXo/Engineering-IoT-Toolkit/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/FaLuXo/Engineering-IoT-Toolkit/actions/workflows/tests.yml) [![Python 3.10–3.13](https://img.shields.io/badge/python-3.10%E2%80%933.13-blue)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A lightweight, open-source Python toolkit for practical engineering calculations, sensor calibration and IoT data processing.

The project is designed for engineering students, makers and developers who need small, reusable utilities without additional runtime dependencies.

## Features

- **Sensor calibration and signal processing:** linear calibration and trailing moving-average filtering.
- **Temperature conversions:** Celsius, Fahrenheit and Kelvin, with absolute-zero validation.
- **Engineering unit conversions:** pressure, power, length and mass.
- **Engineering case studies:** beam response, insulated-box thermal response, concrete quantity estimation and timber joist pre-dimensioning.

## Engineering methodology

The repository documents how assumptions, units, validation evidence and data provenance should be handled in [Engineering Model Methodology](docs/engineering-methodology.md). Passing software tests does not by itself validate a physical model or establish design-code compliance.

## Engineering case studies

1. [Structural beam calculator](projects/structural_beam/README.md) — simply supported beam under full-span uniformly distributed load.
2. [Thermal box models](projects/thermal_box/README.md) — first-order enclosure response and a separate physics-based Ice Box melting model (available on an open pull request).
3. [Concrete slab estimator](projects/construction_estimator/README.md) — concrete volume, waste allowance and material-cost estimation.
4. [Timber mezzanine joist study](projects/wood_mezzanine/README.md) — preliminary elastic bending, shear and optional bearing-stress estimates.

These are educational tools with documented assumptions. They are not certified design software and must not replace applicable codes or qualified engineering review.

## Technical practices demonstrated

This repository is intended to be reviewable as an engineering portfolio, not just a collection of scripts.

| Area | Evidence in the repository |
|---|---|
| Python development | Reusable package under `src/engineering_iot/`, public functions and input validation |
| Numerical engineering | Explicit equations, SI-unit conventions and stated boundary conditions |
| Structural reasoning | Separate beam and timber-joist calculations, with elastic demand estimates distinguished from code checks |
| Thermal modelling | First-order enclosure response, plus report-derived Ice Box model work tracked separately in [PR #2](https://github.com/FaLuXo/Engineering-IoT-Toolkit/pull/2) |
| Construction quantities | Transparent slab-volume and material-cost calculation with an explicit waste allowance |
| Verification | Unit tests, edge-case checks, Python 3.10–3.13 CI and wheel-build verification |
| Technical communication | Project-level explanations of assumptions, model scope, limitations and data provenance |

The case studies are deliberately separated from the installable utility package. This keeps the reusable library small while making the engineering work easy to inspect and reproduce.

## Installation

```bash
git clone https://github.com/FaLuXo/Engineering-IoT-Toolkit.git
cd Engineering-IoT-Toolkit
python -m pip install -e .
```

Python 3.10 or newer is required.

## Usage

```python
from engineering_iot.sensors import linear_calibration, moving_average
from engineering_iot.conversions import convert_pressure
from engineering_iot.temperature import celsius_to_kelvin

print(linear_calibration(512, 0, 1023, 0, 100))
print(moving_average([20, 22, 21, 25, 23], window=3))
print(convert_pressure(1, "bar", "Pa"))
print(celsius_to_kelvin(25))
```

## Input validation

Public numerical functions reject booleans, non-real values, NaN and infinite values. Temperature conversions reject values below absolute zero. Unit names are case-insensitive and surrounding whitespace is ignored. Linear calibration intentionally extrapolates outside the supplied raw calibration interval.

## Testing and package build

```bash
python -m unittest discover -s tests -v
python -m pip wheel . --no-deps --wheel-dir dist
```

GitHub Actions tests Python 3.10–3.13, builds a wheel and checks that the installed package can be imported.

## Project structure

```text
Engineering-IoT-Toolkit/
├── .github/workflows/tests.yml
├── projects/
│   ├── structural_beam/
│   ├── thermal_box/
│   ├── construction_estimator/
│   └── wood_mezzanine/
├── src/engineering_iot/
├── tests/
├── LICENSE
├── README.md
└── pyproject.toml
```

The installable distribution contains the `engineering_iot` package. The `projects/` directory is maintained as repository-level case studies and is not included in the wheel.

## Scope and safety

Structural calculations are simplified educational models. They do not establish code compliance or structural safety. The generic first-order thermal model does not represent phase change. A separate physics-based Ice Box melting model is proposed in [PR #2](https://github.com/FaLuXo/Engineering-IoT-Toolkit/pull/2) and remains subject to review. Cost estimates omit labor, transport, taxes and many construction operations.

## Citation

If you use this toolkit in academic work, cite it using the metadata in [`CITATION.cff`](CITATION.cff).

## Contributing and license

Bug reports, documentation improvements and focused contributions are welcome. Please read the [contribution guide](CONTRIBUTING.md) and add tests for new functionality. For vulnerability reports, follow [SECURITY.md](SECURITY.md). Distributed under the MIT License; see [LICENSE](LICENSE).

## Author

Developed and maintained by FaLuXo.
