"""Basic concrete volume and material-cost estimate for a rectangular slab."""

from dataclasses import dataclass

from engineering_iot._validation import require_finite_number


@dataclass(frozen=True)
class SlabEstimate:
    net_volume_m3: float
    order_volume_m3: float
    material_cost: float


def estimate_slab(length_m: float, width_m: float, thickness_m: float,
                  unit_price_per_m3: float, waste_fraction: float = 0.0) -> SlabEstimate:
    """Estimate slab volume and material cost; currency is caller-defined."""
    names = ("length_m", "width_m", "thickness_m", "unit_price_per_m3", "waste_fraction")
    values = (length_m, width_m, thickness_m, unit_price_per_m3, waste_fraction)
    length_m, width_m, thickness_m, unit_price_per_m3, waste_fraction = (
        require_finite_number(value, name) for value, name in zip(values, names)
    )
    if any(value < 0 for value in (length_m, width_m, thickness_m, unit_price_per_m3, waste_fraction)):
        raise ValueError("Inputs must be non-negative.")
    if length_m == 0 or width_m == 0 or thickness_m == 0:
        raise ValueError("Slab dimensions must be positive.")
    if waste_fraction > 1:
        raise ValueError("Waste fraction must be between 0 and 1.")

    net_volume = require_finite_number(
        length_m * width_m * thickness_m, "net_volume_m3"
    )
    order_volume = require_finite_number(
        net_volume * (1 + waste_fraction), "order_volume_m3"
    )
    material_cost = require_finite_number(
        order_volume * unit_price_per_m3, "material_cost"
    )
    return SlabEstimate(net_volume, order_volume, material_cost)


if __name__ == "__main__":
    estimate = estimate_slab(8.0, 5.0, 0.15, 125.0, waste_fraction=0.05)
    print(f"Net concrete volume: {estimate.net_volume_m3:.3f} m³")
    print(f"Order volume (+5%): {estimate.order_volume_m3:.3f} m³")
    print(f"Estimated material cost: {estimate.material_cost:.2f}")
