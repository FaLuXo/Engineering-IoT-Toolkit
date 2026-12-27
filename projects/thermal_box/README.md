# Insulated Box — Lumped Model, Physical Model and Benchmark

## Models

- `thermal_model.py`: generic first-order, single-node RC enclosure approximation.
- `icebox_physical_model.py`: quasi-steady thermal-resistance model for the Ice Box Challenge, based on section 4 of the supplied final technical report.
- `icebox_benchmark.py`: hourly remaining-time comparison transcribed from the report's section 8.
- `simulate_melting()`: time-resolved trajectory with ice temperature, melted fraction, remaining mass, cube edge and heat flow.

The physical model has two phases: sensible warming of the ice to 0 °C, then melting with a shrinking cube. It recalculates natural convection using the Churchill–Chu correlation and combines the internal convection path with direct wall-to-ice radiation in parallel. The wall and wall-to-air resistances remain fixed; the ice-side resistance changes with cube edge.

For an ice remaining fraction (s=1-f), the cube edge is (a=a_0s^{1/3}) and its exposed area is (A=6a^2). The melting time is integrated numerically down to the 7 mm probe threshold. The model then adds the report's 180 s end-confirmation interval.

## Reproduce the report's base case

```python
from projects.thermal_box.icebox_physical_model import (
    IceBoxParameters, predict_melting_time,
)

result = predict_melting_time(IceBoxParameters())
print(result)
print(f"Total: {result.total_time_s / 3600:.2f} h")
```

The default parameters reproduce the report's nominal 20 °C case: initial convection coefficient about 5.36 W/(m²·K), ice-side resistance about 7.22 K/W, total resistance about 9.37 K/W, and initial heat flow about 2.13 W. The predicted duration is close to 10 hours.


## Time-resolved trajectory

`simulate_melting()` returns sampled time points for the warm-up and melting phases. Each point contains elapsed time, ice temperature, melted fraction, remaining ice mass, cube edge, heat flow and phase. The simulation uses a 2 s integration step by default and can be sampled every 5 minutes:

```python
from projects.thermal_box.icebox_physical_model import IceBoxParameters, simulate_melting

trajectory = simulate_melting(IceBoxParameters(), sample_interval_s=300)
for point in trajectory:
    print(point.elapsed_s / 3600, point.melted_fraction, point.heat_flow_w)
```

The final melting point reaches the report's 7 mm probe-exposure threshold, not complete disappearance of all ice. When the confirmation interval is non-zero, the returned trajectory ends with an additional `confirmation` point 180 seconds later; its melted fraction and residual edge remain unchanged and its heat flow is set to zero. The trajectory is a model output, not measured sensor data.

## Assumptions and limitations

- Quasi-steady resistance network; no spatial temperature field or CFD.
- Ice treated as a lumped body; cube remains geometrically similar as it shrinks. The supplied mass must agree with density × cube volume within a 2% relative tolerance.
- Constant air properties and a fixed Churchill–Chu convection temperature difference.
- The predictor's warm-up phase uses the report's mean driving-temperature approximation; the time-resolved trajectory integrates the lumped heat balance directly. A regression test compares their total durations across four thermal conditions and enforces a 2% agreement envelope.
- During melting, the driving temperature is approximated by ambient temperature, as in the report's remaining-time equation.
- Fixed wall resistance, fixed wall-to-air resistance, and linearised radiation coefficient.
- Correction factors are explicit user parameters; defaults are 1.0. No calibration is inferred from the report benchmark.
- The end threshold represents the probe becoming exposed at a 7 mm residual edge; this is not proof that every ice molecule has melted. The 180 s confirmation is included separately.
- The model does not simulate box-wall thermal storage, water retention, sensor calibration, or the ESP32's adaptive observer and water-based correction logic.

The report's section 8 comparison is not an independent raw logger dataset: it states that the team's bench was unplugged on test day and that comparison values were reconstructed from the model and other groups' results. Keep that provenance caveat when reporting benchmark metrics.

## Run tests

```bash
python -m unittest discover -s tests -v
```


## Generate trajectory plots and report comparison

Install the optional plotting dependency and run the visualization script from the repository root:

```bash
python -m pip install matplotlib
python projects/thermal_box/visualize_icebox.py
```

The script writes a trajectory CSV, a report-comparison CSV, and a four-panel PNG (ice temperature, melted fraction, heat flow, and remaining-time comparison) under `artifacts/icebox/`. The comparison simulation uses the report's section 8 conditions (23.8 °C mean room temperature and −0.2 °C initial ice temperature), rather than the nominal 20 °C / −18 °C base case. The model's remaining-time values are calculated from its simulated time to the 7 mm probe threshold.

The comparison metrics are descriptive only. Section 8 says the team's own bench was unplugged on test day, and the report-level values were reconstructed using model results and other groups' tests. They must not be presented as an independent validation dataset. The PNG/CSV outputs are generated locally and are not committed automatically.
