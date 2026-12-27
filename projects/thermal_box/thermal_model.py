"""First-order lumped thermal model for an insulated enclosure."""

from math import exp, isfinite


def internal_temperature_c(
    time_s: float,
    initial_temp_c: float,
    ambient_temp_c: float,
    overall_u_w_m2k: float,
    area_m2: float,
    effective_capacity_j_k: float,
) -> float:
    """Calculate internal temperature using a single-node RC model."""
    values = (
        time_s, initial_temp_c, ambient_temp_c,
        overall_u_w_m2k, area_m2, effective_capacity_j_k,
    )
    if not all(isfinite(value) for value in values):
        raise ValueError("All inputs must be finite numbers.")
    if time_s < 0 or overall_u_w_m2k < 0 or area_m2 < 0:
        raise ValueError("Time, U-value and area must be non-negative.")
    if effective_capacity_j_k <= 0:
        raise ValueError("Effective thermal capacity must be positive.")

    exponent = -(overall_u_w_m2k * area_m2 * time_s) / effective_capacity_j_k
    return ambient_temp_c + (initial_temp_c - ambient_temp_c) * exp(exponent)


if __name__ == "__main__":
    print("Example: modeled internal temperature after 2 hours")
    temperature = internal_temperature_c(
        time_s=7200,
        initial_temp_c=5.0,
        ambient_temp_c=20.0,
        overall_u_w_m2k=1.2,
        area_m2=0.25,
        effective_capacity_j_k=8_000.0,
    )
    print(f"{temperature:.2f} °C")
