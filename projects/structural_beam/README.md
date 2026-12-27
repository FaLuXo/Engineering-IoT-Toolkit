# Simply Supported Beam Calculator

A small Python case study for a prismatic, simply supported beam carrying a uniformly distributed load over its full span.

## Model

Inputs: span L (m), uniformly distributed load q (N/m), Young's modulus E (Pa), and second moment of area I (m⁴). The load is the total line load on the beam; if a floor area load is used, convert it to a line load using the relevant tributary width before calling the function.

For this loading and support condition:

- Reaction at each support: R = qL / 2
- Maximum bending moment: Mmax = qL² / 8
- Maximum elastic deflection: δmax = 5qL⁴ / (384EI)

The deflection formula assumes linear-elastic Euler–Bernoulli beam theory and small displacements.

## Reference example

Run the script from the repository root:

```bash
python projects/structural_beam/beam_calculator.py
```

For the included 4.0 m beam with a 2,000 N/m full-span UDL, E = 210 GPa and I = 8.0 × 10⁻⁶ m⁴, the expected results are:

| Quantity | Result |
|---|---:|
| Left and right reactions | 4,000 N each |
| Maximum bending moment | 4,000 N·m |
| Maximum elastic deflection | 3.968 mm |

These values are a reproducibility check for the stated idealized load case, not a real member design.

## Limits

This is an educational calculation for one load case and one support condition. It does not check shear resistance, buckling, vibration, connections, serviceability criteria, load combinations, or any national design code. Do not use it alone to size a real structure.
