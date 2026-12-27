# Concrete Slab Quantity Estimator

A transparent quantity and material-cost estimator for a simple rectangular concrete slab.

## Inputs and outputs

Inputs: length, width, thickness, and concrete unit price. Outputs: geometric volume and estimated material cost.

The calculation is:

V = L × W × e

Cost = V × unit price

An optional waste factor can be applied to the volume before estimating cost.

## Run

```bash
python projects/construction_estimator/slab_estimator.py
```

## Limits

This estimates concrete volume only. It excludes formwork, reinforcement, sub-base, excavation, pumping, labor, transport, taxes, and construction tolerances. It is not a structural design or a complete bill of quantities.
