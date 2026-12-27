# Engineering Model Methodology

This repository contains educational engineering utilities and case studies. The purpose of this guide is to make the boundary between a calculation, a model prediction and a design verification explicit.

## 1. Define the physical problem

Before implementing equations, document:
- The physical system and the component being modelled.
- Geometry, supports, boundary conditions and load cases.
- Input and output quantities, including SI units.
- The source and status of each input: measured, specified, assumed, estimated or fitted.

Do not silently mix these categories. A value copied from a report is not automatically a measurement from the current experiment.

## 2. State the model

Document the governing equations and the conditions under which they apply. Identify simplifications such as:
- Linear-elastic response and small displacement.
- Lumped thermal capacity or quasi-steady heat transfer.
- Uniform loading or idealized supports.
- Constant material properties.

Where an assumption materially affects the result, explain its likely direction of influence or identify it as an uncertainty requiring further study.

## 3. Verify the implementation

Use multiple levels of checks where practical:
1. Input validation for units, finite values and physically invalid ranges.
2. Analytical reference cases with known results.
3. Limiting cases, such as zero load or zero elapsed time.
4. Sensitivity and numerical convergence checks for iterative or discretized models.
5. Independent experimental comparison when raw, traceable measurements are available.

A test suite passing proves that the tested software behavior matches the tested expectations. It does not by itself validate that the physical model represents reality.

## 4. Report uncertainty and provenance

For every comparison, identify:
- Whether data are raw measurements, processed measurements, report-derived values or simulations.
- Sensor calibration and measurement limitations, if known.
- The metric used and the exact samples compared.
- Any calibration factors and whether they were fitted on the same data used for evaluation.

Do not describe a comparison against reconstructed or model-derived values as independent experimental validation.

## 5. Separate calculation from design verification

An elastic stress or deflection calculation is not automatically a structural design check. A code-based verification may require, depending on the system and jurisdiction:
- Design actions and load combinations.
- Material characteristic strengths and design values.
- Partial and modification factors.
- Stability, connection, bearing and serviceability checks.
- Exposure, durability and construction-stage conditions.

If these inputs or checks are missing, report the calculation as preliminary and list the missing requirements. Do not infer a pass/fail result.

## 6. Reproducibility

A useful engineering example should include:
- A runnable command or minimal code sample.
- Explicit input values and units.
- Expected outputs or a reference test.
- Dependency requirements.
- Assumptions, limitations and data provenance.

Generated plots and CSV files should be reproducible from tracked code and documented inputs. Do not commit private or untraceable experimental data.
