# Engineering Case Studies

Four reproducible engineering studies accompany the core Python toolkit:

1. **Structural beam calculator** — reactions, bending moment and elastic deflection for a simply supported beam under full-span UDL.
2. **Thermal box model** — first-order lumped thermal response and experimental comparison metrics (MAE, RMSE and bias).
3. **Construction quantity estimator** — concrete volume, waste allowance and material-cost estimate for a rectangular slab.
4. **Timber mezzanine joist study** — preliminary elastic bending, shear and optional bearing stress estimates, plus a separate long-term deflection helper.

These are educational pre-design tools, not substitutes for validated engineering software, applicable design codes or qualified engineering review.

Run examples from the repository root:

```bash
python projects/structural_beam/beam_calculator.py
python projects/thermal_box/thermal_model.py
python projects/construction_estimator/slab_estimator.py
python projects/wood_mezzanine/mezzanine_joist.py
```

The projects directory is repository-level case-study material and is not included in the installable Python wheel.
