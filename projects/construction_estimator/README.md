# Concrete Slab Quantity Estimator

A transparent quantity and material-cost estimator for a simple rectangular concrete slab.

## Inputs and outputs

Inputs (SI units): length L (m), width W (m), thickness e (m), concrete unit price (currency/m³), and optional waste fraction (dimensionless, from 0 to 1). Outputs are net geometric volume (m³), order volume including waste (m³), and estimated material cost in the same currency as the unit price.

The calculation is:

- Net volume: V = L × W × e
- Order volume: Vorder = V × (1 + waste fraction)
- Material cost: C = Vorder × unit price

The waste fraction is applied to the volume before cost calculation. A value of 0.05 means 5% additional volume. The calculator does not select a waste allowance or currency for the user.

## Run

```bash
python projects/construction_estimator/slab_estimator.py
```

## Limits

This estimates concrete volume only. It excludes formwork, reinforcement, sub-base, excavation, pumping, labor, transport, taxes, and construction tolerances. It is not a structural design or a complete bill of quantities.
