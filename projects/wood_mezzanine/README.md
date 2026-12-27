# Timber Mezzanine — Preliminary Joist Study

This case study estimates the response of **one simply supported timber joist** carrying:
- a uniformly distributed floor load converted to a line load using the joist spacing; and
- an optional point load applied at midspan.

It reports support reactions, the maximum bending moment, the midspan elastic deflection and (when section modulus is supplied) the maximum nominal bending stress.

## Model

For span L, line load q and central point load P:

- R_left = R_right = qL/2 + P/2
- M_max = qL²/8 + PL/4
- δ_mid = 5qL⁴/(384EI) + PL³/(48EI)
- σ_max = M_max/W

The floor line load is q = p × s, where p is the area load (kN/m²) and s is the joist spacing (m). The implementation converts kN/m to N/m.

## Run

From the repository root:

```bash
python projects/wood_mezzanine/mezzanine_joist.py
```

## Important limitations

This is a simplified educational pre-dimensioning model for an isolated joist with ideal simple supports, a full-span uniformly distributed load and a point load exactly at midspan. It assumes linear-elastic Euler–Bernoulli behavior, small deflections and constant section properties.

It does **not** verify timber strength classes, duration/service classes, creep, lateral-torsional stability, shear, bearing, connections, vibration, fire, load combinations, robustness, support beams, columns, foundations or compliance with Eurocodes/local Ecuadorian requirements. It is not a construction design. A qualified structural engineer must verify the complete structure and applicable code before use.
