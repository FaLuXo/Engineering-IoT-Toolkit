"""First-order lumped thermal model for an insulated enclosure."""
from math import exp
from engineering_iot._validation import require_finite_number

def internal_temperature_c(time_s: float, initial_temp_c: float, ambient_temp_c: float,
                           overall_u_w_m2k: float, area_m2: float,
                           effective_capacity_j_k: float) -> float:
    """Calculate internal temperature using a single-node RC model."""
    names = ("time_s", "initial_temp_c", "ambient_temp_c", "overall_u_w_m2k",
             "area_m2", "effective_capacity_j_k")
    vals = (time_s, initial_temp_c, ambient_temp_c, overall_u_w_m2k,
            area_m2, effective_capacity_j_k)
    time_s, initial_temp_c, ambient_temp_c, overall_u_w_m2k, area_m2, effective_capacity_j_k = (
        require_finite_number(v, n) for v, n in zip(vals, names))
    if time_s < 0 or overall_u_w_m2k < 0 or area_m2 < 0:
        raise ValueError("Time, U-value and area must be non-negative.")
    if effective_capacity_j_k <= 0:
        raise ValueError("Effective thermal capacity must be positive.")
    exponent = -(overall_u_w_m2k * area_m2 * time_s) / effective_capacity_j_k
    result = ambient_temp_c + (initial_temp_c - ambient_temp_c) * exp(exponent)
    return require_finite_number(result, "modeled temperature")

if __name__ == "__main__":
    print(f"Modeled internal temperature after 2 hours: {internal_temperature_c(7200, 5, 20, 1.2, 0.25, 8000):.2f} °C")
