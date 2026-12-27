# Insulated Box — Lumped Thermal Model

A first-order transient model for estimating the temperature of the air and contents represented by one effective thermal capacitance inside an insulated enclosure.

## Model

The model uses:

C dT/dt = UA (T_ambient - T)

where C is the effective thermal capacitance (J/K), U is an overall heat-transfer coefficient (W/m²K), A is the envelope area (m²), and T is the modeled internal temperature (°C).

For constant ambient temperature and constant properties:

T(t) = T_ambient + (T_initial - T_ambient) exp(-UA t / C)

## Run

```bash
python projects/thermal_box/thermal_model.py
```

## Assumptions and limits

This is a lumped, single-node approximation. It assumes uniform internal temperature, constant ambient temperature and constant thermal properties. It does not resolve wall layers, thermal bridges, ventilation, radiation separately, phase change or melting ice. It is a starting point for model development, not a validated prediction of a real cooler.
