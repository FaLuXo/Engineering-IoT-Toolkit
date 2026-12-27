# Timber Mezzanine — Preliminary Joist Study

This case study estimates the elastic response of one simply supported timber joist. It includes a reference example using the previously discussed joist geometry: **70 × 200 mm**, **3.05 m span** and **300 mm spacing**.

## Reference case inputs

| Input | Value | Note |
|---|---:|---|
| Joist width | 70 mm | Rectangular section |
| Joist depth | 200 mm | Assumed bending depth |
| Clear span | 3.05 m | Simply supported idealization |
| Joist spacing | 300 mm | Tributary width |
| Area load | 300 kg/m² = 2.943 kN/m² | Converted with g = 9.81 m/s² |
| Young's modulus | 11 GPa | Illustrative mean-modulus assumption; verify for the specified timber and conditions |

For a rectangular section, I = b h³/12 and W = b h²/6. The example calculates these properties from the dimensions rather than hard-coding them.

## Reference calculation results

For the assumptions above and **without an additional point load**, the model gives approximately:

- Line load: 882.9 N/m
- Reaction at each support: 1.346 kN
- Maximum bending moment: 1.027 kN·m
- Elastic midspan deflection: 1.94 mm
- Nominal bending stress: 2.20 MPa

These are analytical elastic results for the stated idealized load case, not an approval that the joist is safe. The 300 kg/m² input is treated as a single area load; its composition (permanent, imposed, finishes, self-weight) has not been established here.

## Model

For span L, line load q and central point load P:

- R_left = R_right = qL/2 + P/2
- M_max = qL²/8 + PL/4
- δ_mid = 5qL⁴/(384EI) + PL³/(48EI)
- σ_max = M_max/W

The floor line load is q = p × s, where p is the area load (kN/m²) and s is joist spacing (m). The implementation converts kN/m to N/m.

## Run

From the repository root:

```bash
python projects/wood_mezzanine/mezzanine_joist.py
```

## Important limitations

This is a simplified educational pre-dimensioning model for an isolated joist with ideal simple supports, a full-span uniformly distributed load and an optional point load exactly at midspan. It assumes linear-elastic Euler–Bernoulli behavior, small deflections and constant section properties.

It does **not** verify timber strength design values, load-duration or service classes, moisture, creep, lateral-torsional stability, shear, bearing, connections, vibration, fire, load combinations, robustness, support beams, columns, foundations or compliance with Eurocodes/local Ecuadorian requirements. Self-weight must be included in a properly defined load model and must not be double-counted. A qualified structural engineer must verify the complete structure and applicable code before use.
