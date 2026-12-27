"""Educational preliminary model for one simply supported timber joist."""
from dataclasses import dataclass
from engineering_iot._validation import require_finite_number

@dataclass(frozen=True)
class JoistResult:
    line_load_n_per_m: float
    left_reaction_n: float
    right_reaction_n: float
    max_moment_nm: float
    midspan_deflection_m: float
    max_bending_stress_pa: float | None
    max_shear_force_n: float
    max_rectangular_shear_stress_pa: float | None
    support_bearing_stress_pa: float | None

def rectangular_section_properties(width_m: float, depth_m: float) -> tuple[float, float]:
    """Return second moment I and elastic section modulus W for a rectangle."""
    width_m = require_finite_number(width_m, "width_m")
    depth_m = require_finite_number(depth_m, "depth_m")
    if width_m <= 0 or depth_m <= 0:
        raise ValueError("Section dimensions must be positive.")
    try:
        inertia = width_m * depth_m**3 / 12
        modulus = width_m * depth_m**2 / 6
    except OverflowError as exc:
        raise ValueError("Section dimensions produce unrepresentable properties.") from exc
    return (
        require_finite_number(inertia, "second_moment_m4"),
        require_finite_number(modulus, "section_modulus_m3"),
    )

def analyze_joist(span_m: float, floor_load_kn_per_m2: float, joist_spacing_m: float,
                  young_modulus_pa: float, second_moment_m4: float,
                  point_load_n: float = 0.0, section_modulus_m3: float | None = None,
                  section_width_m: float | None = None, section_depth_m: float | None = None,
                  bearing_length_m: float | None = None) -> JoistResult:
    """Analyze UDL and a central point load; report elastic stresses only."""
    names = ("span_m", "floor_load_kn_per_m2", "joist_spacing_m", "young_modulus_pa",
             "second_moment_m4", "point_load_n")
    values = (span_m, floor_load_kn_per_m2, joist_spacing_m, young_modulus_pa,
              second_moment_m4, point_load_n)
    vals = dict(zip(names, (require_finite_number(v, n) for v, n in zip(values, names))))
    if any(v < 0 for v in vals.values()):
        raise ValueError("Loads and dimensions must be non-negative.")
    L, p, spacing, E, I, P = (vals[n] for n in names)
    if L <= 0 or spacing <= 0 or E <= 0 or I <= 0:
        raise ValueError("Span, spacing, modulus and inertia must be positive.")
    optional_names = ("section_modulus_m3", "section_width_m", "section_depth_m", "bearing_length_m")
    optional_values = (section_modulus_m3, section_width_m, section_depth_m, bearing_length_m)
    opt = {n: (None if v is None else require_finite_number(v, n))
           for n, v in zip(optional_names, optional_values)}
    if any(v is not None and v <= 0 for v in opt.values()):
        raise ValueError("Optional section and bearing dimensions must be positive.")
    b, h, lb = opt["section_width_m"], opt["section_depth_m"], opt["bearing_length_m"]
    if (b is None) != (h is None):
        raise ValueError("Section width and depth must be supplied together.")
    if lb is not None and b is None:
        raise ValueError("Section width is required to calculate bearing stress.")
    # When rectangular dimensions are supplied, prevent internally inconsistent
    # geometry inputs from silently producing unrelated stress and deflection results.
    if b is not None:
        try:
            expected_i = require_finite_number(b * h**3 / 12, "expected second moment")
        except OverflowError as exc:
            raise ValueError("Section dimensions produce unrepresentable properties.") from exc
        if abs(I - expected_i) > max(abs(expected_i), 1e-30) * 1e-6:
            raise ValueError("second_moment_m4 is inconsistent with the supplied rectangular section.")
        if opt["section_modulus_m3"] is not None:
            try:
                expected_w = require_finite_number(b * h**2 / 6, "expected section modulus")
            except OverflowError as exc:
                raise ValueError("Section dimensions produce unrepresentable properties.") from exc
            if abs(opt["section_modulus_m3"] - expected_w) > max(abs(expected_w), 1e-30) * 1e-6:
                raise ValueError("section_modulus_m3 is inconsistent with the supplied rectangular section.")
    try:
        q = p * spacing * 1000
        reaction = q * L / 2 + P / 2
        moment = q * L**2 / 8 + P * L / 4
        deflection = 5*q*L**4/(384*E*I) + P*L**3/(48*E*I)
        bending = moment / opt["section_modulus_m3"] if opt["section_modulus_m3"] else None
        shear = 1.5 * reaction / (b*h) if b is not None else None
        bearing = reaction / (b*lb) if lb is not None else None
    except OverflowError as exc:
        raise ValueError("Inputs produce an unrepresentable joist result.") from exc
    outputs = (
        ("line_load_n_per_m", q),
        ("support_reaction_n", reaction),
        ("maximum_moment_nm", moment),
        ("midspan_deflection_m", deflection),
        ("maximum_bending_stress_pa", bending),
        ("maximum_rectangular_shear_stress_pa", shear),
        ("support_bearing_stress_pa", bearing),
    )
    checked = {
        name: (None if value is None else require_finite_number(value, name))
        for name, value in outputs
    }
    reaction_checked = checked["support_reaction_n"]
    return JoistResult(
        checked["line_load_n_per_m"],
        reaction_checked,
        reaction_checked,
        checked["maximum_moment_nm"],
        checked["midspan_deflection_m"],
        checked["maximum_bending_stress_pa"],
        reaction_checked,
        checked["maximum_rectangular_shear_stress_pa"],
        checked["support_bearing_stress_pa"],
    )


@dataclass(frozen=True)
class JoistScreeningResult:
    """Demand/capacity ratios against user-supplied design limits only."""
    bending_ratio: float
    shear_ratio: float
    bearing_ratio: float
    deflection_ratio: float
    all_limits_met: bool


def screen_joist_demands(
    result: JoistResult,
    bending_design_strength_pa: float,
    shear_design_strength_pa: float,
    bearing_design_strength_pa: float,
    deflection_limit_m: float,
) -> JoistScreeningResult:
    """Compare elastic demands with explicit user-supplied limits.

    This is a transparent demand/capacity screening helper, not a timber-code
    verification. The caller is responsible for selecting valid design
    strengths and a deflection limit from the applicable standard, grade,
    service class, load duration, load combinations and support conditions.
    """
    if not isinstance(result, JoistResult):
        raise ValueError("result must be a JoistResult.")
    names = (
        "bending_design_strength_pa", "shear_design_strength_pa",
        "bearing_design_strength_pa", "deflection_limit_m",
    )
    values = (
        bending_design_strength_pa, shear_design_strength_pa,
        bearing_design_strength_pa, deflection_limit_m,
    )
    limits = {
        name: require_finite_number(value, name)
        for name, value in zip(names, values)
    }
    if any(value <= 0 for value in limits.values()):
        raise ValueError("All design limits must be finite and positive.")
    raw_demands = (
        result.max_bending_stress_pa,
        result.max_rectangular_shear_stress_pa,
        result.support_bearing_stress_pa,
    )
    if any(value is None for value in raw_demands):
        raise ValueError(
            "Bending, shear and bearing stresses must be available; "
            "supply section modulus, width, depth and bearing length."
        )
    demand_names = (
        "max_bending_stress_pa",
        "max_rectangular_shear_stress_pa",
        "support_bearing_stress_pa",
        "midspan_deflection_m",
    )
    demands = tuple(
        require_finite_number(value, name)
        for value, name in zip(
            (*raw_demands, result.midspan_deflection_m), demand_names
        )
    )
    if any(value < 0 for value in demands):
        raise ValueError("All demand values must be non-negative.")
    ratios = tuple(
        require_finite_number(demand / limit, "demand/capacity ratio")
        for demand, limit in zip(
            demands,
            (
                limits["bending_design_strength_pa"],
                limits["shear_design_strength_pa"],
                limits["bearing_design_strength_pa"],
                limits["deflection_limit_m"],
            ),
        )
    )
    return JoistScreeningResult(*ratios, all(ratio <= 1.0 for ratio in ratios))

def long_term_deflection(permanent_instantaneous_m: float, variable_instantaneous_m: float,
                         k_def: float, psi_2: float) -> float:
    """Estimate final deflection: dG(1+kdef)+dQ(1+psi2*kdef).

    Creep and quasi-permanent factors must be selected by the engineer from
    the applicable code and service conditions; this helper selects none.
    """
    names = ("permanent_instantaneous_m", "variable_instantaneous_m", "k_def", "psi_2")
    vals = {n: require_finite_number(v, n) for n, v in zip(
        names, (permanent_instantaneous_m, variable_instantaneous_m, k_def, psi_2))}
    if vals["permanent_instantaneous_m"] < 0 or vals["variable_instantaneous_m"] < 0:
        raise ValueError("Deflection components must be non-negative.")
    if vals["k_def"] < 0 or not 0 <= vals["psi_2"] <= 1:
        raise ValueError("k_def must be non-negative and psi_2 must be between 0 and 1.")
    try:
        result = (
            vals["permanent_instantaneous_m"] * (1 + vals["k_def"])
            + vals["variable_instantaneous_m"]
            * (1 + vals["psi_2"] * vals["k_def"])
        )
    except OverflowError as exc:
        raise ValueError("Inputs produce an unrepresentable final deflection.") from exc
    return require_finite_number(result, "final_deflection_m")

if __name__ == "__main__":
    b, h, L, spacing = 0.070, 0.200, 3.05, 0.300
    I, W = rectangular_section_properties(b, h)
    result = analyze_joist(L, 300*9.81/1000, spacing, 11e9, I,
                           section_modulus_m3=W, section_width_m=b,
                           section_depth_m=h, bearing_length_m=0.070)
    print(f"Line load: {result.line_load_n_per_m:.1f} N/m")
    print(f"Reaction: {result.left_reaction_n:.1f} N")
    print(f"Moment: {result.max_moment_nm:.3f} N.m")
    print(f"Elastic deflection: {result.midspan_deflection_m*1000:.3f} mm")
    print(f"Nominal bending stress: {result.max_bending_stress_pa/1e6:.3f} MPa")
    print(f"Elastic rectangular shear estimate: {result.max_rectangular_shear_stress_pa/1e6:.3f} MPa")
    print(f"Average bearing stress: {result.support_bearing_stress_pa/1e6:.3f} MPa")
    print("No code resistance or structural safety verification is performed.")
