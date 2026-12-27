# Insulated Box — Lumped Thermal Model

A first-order transient model for an insulated enclosure.

## Model

`C dT/dt = UA (T_ambient - T)`

For constant ambient temperature and properties:

`T(t) = T_ambient + (T_initial - T_ambient) exp(-UA t / C)`

C is effective thermal capacitance (J/K), U is overall heat-transfer coefficient (W/m²K), and A is envelope area (m²).

## Experimental comparison

`experimental_metrics.py` returns MAE, RMSE and mean bias (predicted minus measured), in °C, for aligned prediction and measurement series. The samples must have equal non-zero lengths. This does not fit parameters or validate sensor calibration.

## Assumptions and limits

The model assumes uniform internal temperature, constant ambient temperature and constant properties. It does not resolve wall layers, thermal bridges, ventilation, radiation separately, phase change or melting ice. It is a starting point, not a validated prediction of a real cooler.

Run with `python projects/thermal_box/thermal_model.py`.
