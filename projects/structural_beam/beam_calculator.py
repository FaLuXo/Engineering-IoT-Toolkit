"""Educational simply supported beam under a full-span UDL."""

from dataclasses import dataclass

from engineering_iot._validation import require_finite_number


@dataclass(frozen=True)
class BeamResult:
    left_reaction_n: float
    right_reaction_n: float
    max_moment_nm: float
    max_deflection_m: float


def analyze_udl(span_m: float, load_n_per_m: float, young_modulus_pa: float,
                second_moment_m4: float) -> BeamResult:
    """Return reactions, maximum moment and maximum deflection.

    Assumes a prismatic, simply supported Euler-Bernoulli beam,
    linear-elastic material, small deflection and a UDL over the full span.
    The equations and load case are unchanged; inputs must be finite.
    """
    span_m, load_n_per_m, young_modulus_pa, second_moment_m4 = (
        require_finite_number(value, name)
        for value, name in (
            (span_m, "span_m"),
            (load_n_per_m, "load_n_per_m"),
            (young_modulus_pa, "young_modulus_pa"),
            (second_moment_m4, "second_moment_m4"),
        )
    )
    values = (span_m, load_n_per_m, young_modulus_pa, second_moment_m4)
    if any(value < 0 for value in values):
        raise ValueError("Inputs must be non-negative.")
    if span_m == 0 or young_modulus_pa == 0 or second_moment_m4 == 0:
        raise ValueError("Span, Young's modulus and second moment must be positive.")

    try:
        reaction = load_n_per_m * span_m / 2
        moment = load_n_per_m * span_m**2 / 8
        deflection = (
            5 * load_n_per_m * span_m**4
            / (384 * young_modulus_pa * second_moment_m4)
        )
    except OverflowError as exc:
        raise ValueError("Inputs produce an unrepresentable beam result.") from exc

    return BeamResult(
        require_finite_number(reaction, "support reaction"),
        require_finite_number(reaction, "support reaction"),
        require_finite_number(moment, "maximum moment"),
        require_finite_number(deflection, "maximum deflection"),
    )


if __name__ == "__main__":
    result = analyze_udl(4.0, 2_000.0, 210e9, 8.0e-6)
    print("Example: 4 m steel beam, 2 kN/m UDL")
    print(f"Support reactions: {result.left_reaction_n:.1f} N each")
    print(f"Maximum moment: {result.max_moment_nm:.1f} N.m")
    print(f"Maximum deflection: {result.max_deflection_m * 1e3:.3f} mm")
