"""Educational preliminary model for one simply supported timber joist."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class JoistResult:
    line_load_n_per_m: float
    left_reaction_n: float
    right_reaction_n: float
    max_moment_nm: float
    midspan_deflection_m: float
    max_bending_stress_pa: float | None


def rectangular_section_properties(width_m: float, depth_m: float) -> tuple[float, float]:
    """Return second moment I and elastic section modulus W for a rectangle.

    The depth is measured in the direction of bending.
    """
    if not all(isfinite(value) for value in (width_m, depth_m)):
        raise ValueError("Section dimensions must be finite.")
    if width_m <= 0 or depth_m <= 0:
        raise ValueError("Section dimensions must be positive.")
    second_moment = width_m * depth_m**3 / 12
    section_modulus = width_m * depth_m**2 / 6
    return second_moment, section_modulus


def analyze_joist(
    span_m: float,
    floor_load_kn_per_m2: float,
    joist_spacing_m: float,
    young_modulus_pa: float,
    second_moment_m4: float,
    point_load_n: float = 0.0,
    section_modulus_m3: float | None = None,
) -> JoistResult:
    """Analyze a simply supported joist with UDL and a central point load.

    The floor area load is converted to a line load using joist spacing.
    The point load is assumed to act at midspan. No code resistance check
    or safety factor is applied.
    """
    values = (
        span_m, floor_load_kn_per_m2, joist_spacing_m,
        young_modulus_pa, second_moment_m4, point_load_n,
    )
    if not all(isfinite(value) for value in values):
        raise ValueError("All numeric inputs must be finite.")
    if any(value < 0 for value in values):
        raise ValueError("Loads and dimensions must be non-negative.")
    if span_m <= 0 or joist_spacing_m <= 0:
        raise ValueError("Span and joist spacing must be positive.")
    if young_modulus_pa <= 0 or second_moment_m4 <= 0:
        raise ValueError("Young's modulus and second moment must be positive.")
    if section_modulus_m3 is not None:
        if not isfinite(section_modulus_m3) or section_modulus_m3 <= 0:
            raise ValueError("Section modulus must be finite and positive.")

    line_load = floor_load_kn_per_m2 * joist_spacing_m * 1_000
    reaction = line_load * span_m / 2 + point_load_n / 2
    max_moment = line_load * span_m**2 / 8 + point_load_n * span_m / 4
    deflection = (
        5 * line_load * span_m**4 / (384 * young_modulus_pa * second_moment_m4)
        + point_load_n * span_m**3 / (48 * young_modulus_pa * second_moment_m4)
    )
    stress = max_moment / section_modulus_m3 if section_modulus_m3 else None

    return JoistResult(
        line_load_n_per_m=line_load,
        left_reaction_n=reaction,
        right_reaction_n=reaction,
        max_moment_nm=max_moment,
        midspan_deflection_m=deflection,
        max_bending_stress_pa=stress,
    )


if __name__ == "__main__":
    # Study case based on previously discussed joist geometry.
    # 300 kg/m² is converted to kN/m² using g = 9.81 m/s².
    # E = 11 GPa is an illustrative mean-modulus assumption for C24;
    # verify the grade, moisture/service class and design value for the project.
    span = 3.05
    width = 0.070
    depth = 0.200
    floor_load = 300 * 9.81 / 1_000
    spacing = 0.300
    young_modulus = 11e9
    second_moment, section_modulus = rectangular_section_properties(width, depth)

    result = analyze_joist(
        span_m=span,
        floor_load_kn_per_m2=floor_load,
        joist_spacing_m=spacing,
        young_modulus_pa=young_modulus,
        second_moment_m4=second_moment,
        section_modulus_m3=section_modulus,
    )
    print("C24 study geometry — preliminary elastic calculation only")
    print(f"Span: {span:.2f} m | Section: {width*1e3:.0f} x {depth*1e3:.0f} mm")
    print(f"Area load: {floor_load:.3f} kN/m² | Joist spacing: {spacing:.3f} m")
    print(f"Line load: {result.line_load_n_per_m:.1f} N/m")
    print(f"Support reactions: {result.left_reaction_n:.1f} N each")
    print(f"Maximum moment: {result.max_moment_nm:.1f} N.m")
    print(f"Elastic midspan deflection: {result.midspan_deflection_m*1e3:.2f} mm")
    print(f"Nominal bending stress: {result.max_bending_stress_pa/1e6:.2f} MPa")
    print("No resistance, stability, vibration or code-compliance check is performed.")
