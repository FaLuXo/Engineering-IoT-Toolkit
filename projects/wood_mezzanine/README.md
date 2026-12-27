# Timber Mezzanine — Preliminary Joist Study

Reference geometry: **70 × 200 mm**, **3.05 m span**, **300 mm spacing**, and a total area load of **300 kg/m²** converted using g = 9.81 m/s². Young's modulus is assumed to be 11 GPa for an illustrative elastic calculation.

## Reference elastic results

- Line load: 882.9 N/m
- Reaction at each support: 1.346 kN
- Maximum bending moment: 1.027 kN·m
- Elastic midspan deflection: 1.94 mm
- Nominal bending stress: 2.20 MPa
- Maximum rectangular-section shear stress: 0.144 MPa
- Average support bearing stress for 70 mm bearing length: 0.275 MPa

## Equations

For span L, line load q and central point load P:

- R = qL/2 + P/2
- Mmax = qL²/8 + PL/4
- Vmax = R
- δmid = 5qL⁴/(384EI) + PL³/(48EI)
- σm = Mmax/W
- τmax = 1.5V/(b h), rectangular section
- σc,90,avg = R/(b × bearing length)

The optional long-term deflection helper applies δfin = δG(1+kdef) + δQ(1+ψ2 kdef). The engineer must supply appropriate code-derived factors and separate permanent/variable instantaneous deflections.

## Optional demand/capacity screening

The `screen_joist_demands()` helper compares the calculated elastic bending, rectangular shear and average bearing stresses, plus midspan deflection, against four explicit positive limits supplied by the caller. It returns each demand/limit ratio and a combined boolean indicating whether all supplied limits are met.

The helper does **not** select design strengths or deflection limits. Those values must be established independently from the applicable design standard and the actual timber grade, service class, load duration, load combinations, bearing conditions and project requirements. A ratio below 1.0 only means that the calculated demand is below the particular user-supplied limit; it is not evidence of code compliance or structural safety.

## Limits

Shear and bearing are elastic stress estimates only. No timber strength comparison, material modification factors, load combinations, stability, connection, vibration or code serviceability checks are performed. The 300 kg/m² load has not been separated into permanent and variable components. Support beams, columns, foundations and complete structure are outside scope. Do not use this tool as a safety approval or construction design; qualified engineering review and applicable local codes are required.

Run with `python projects/wood_mezzanine/mezzanine_joist.py`.


## Additional input consistency check

When rectangular width and depth are supplied for shear or bearing stress, the calculator now verifies that the supplied second moment of area matches I = b h³/12. If a section modulus is also supplied, it verifies W = b h²/6. This prevents a common silent error where deflection, bending stress and shear/bearing stress are calculated from incompatible section properties.

This remains an elastic analysis only. A future code-based verification must explicitly require the applicable timber grade strengths, service class, load-duration class, modification factors, partial factors, and local design standard before reporting utilization or pass/fail. No such values are inferred here.
