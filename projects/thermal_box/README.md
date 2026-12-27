# Insulated Box — Lumped Thermal Model and Ice Box Benchmark

The core model in `thermal_model.py` is a first-order single-node RC approximation:

`C dT/dt = UA (T_ambient - T)`

For constant ambient temperature and properties:

`T(t) = T_ambient + (T_initial - T_ambient) exp(-UA t / C)`

It is useful for basic transient enclosure calculations, but it does **not** model the Ice Box Challenge's full thermal-resistance network, shrinking ice area, natural convection correlation, radiation, latent heat, meltwater retention or physical end-of-melt detection.

## Ice Box Challenge report benchmark

`icebox_benchmark.py` stores the hourly remaining-time comparison and test summary transcribed from the supplied *Ice Box Challenge — Final Technical Report*, especially its sections 7 and 8 (printed pages 23–28).

| Report quantity | Value |
|---|---:|
| Ice mass / edge | 114.6 g / 50 mm |
| Initial ice core temperature in reported test | -0.2 °C |
| Mean room temperature | 23.8 °C |
| Reported test duration | 470 min (7 h 50) |
| Model re-run under test conditions | 485 min (8 h 05) |
| Baseline prediction at 20 °C | 600 min (10 h) |
| Final correction factor | 0.96 |
| Water collected | 107.3 g |

For the eight hourly checkpoints (0–7 h), the remaining-time errors (prediction minus reported real remaining time) give:

- MAE: **7.25 min**
- RMSE: **7.95 min**
- Mean signed bias: **-2.00 min**

**Data provenance limitation:** the report explicitly says the team's own bench was unplugged during the test day. Section 8 comparison values were reconstructed from the team's model, calibrated against results obtained by other groups. Treat these as report-level benchmark values, not raw independent sensor logs. The report describes a 3.3% total-time gap between the 485 min model re-run and the 470 min reported test.

## Physical model details in the report

The report's refined firmware model uses a resistance network with external convection/radiation, porous-wall conduction, inner-wall-to-air convection, air-to-ice natural convection, and direct wall-to-ice radiation. The ice edge shrinks as `a = a0 (1-f)^(1/3)`; the ice area is `6a²`. Ice warming is treated separately from melting, which uses latent heat of fusion. The report gives an initial total resistance of about 9.37 K/W and initial heat flow about 2.13 W at 20 °C.

The report's predicted end is not merely a model threshold: it uses sensor evidence, including a warm ice-core probe, stable collected water and a minimum measured melted fraction. These are important distinctions from a simple temperature-only model.

## Experimental comparison metrics

`experimental_metrics.py` returns MAE, RMSE and mean bias for equal-length, non-empty, time-aligned predicted and measured temperature series. `icebox_benchmark.py` provides the report's hourly remaining-time benchmark and metrics.

## Run

```bash
python -m unittest discover -s tests -v
python projects/thermal_box/thermal_model.py
```
