"""Basic concrete volume and material-cost estimate for a rectangular slab."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class SlabEstimate:
    net_volume_m3: float
    order_volume_m3: float
    material_cost: float


def estimate_slab(length_m: float, width_m: float, thickness_m: float,
                  unit_price_per_m3: float, waste_fraction: float = 0.0) -> SlabEstimate:
    """Estimate slab volume and concrete material cost.

    waste_fraction is a decimal proportion: 0.05 represents 5% extra.
    """
    values = (length_m, width_m, thickness_m, unit_price_per_m3, waste_fraction)
    if not all(isfinite(value) for value in values):
        raise ValueError("All inputs must be finite numbers.")
    if any(value < 0 for value in values):
        raise ValueError("Inputs must be non-negative.")
    if length_m == 0 or width_m == 0 or thickness_m == 0:
        raise ValueError("Slab dimensions must be positive.")
    if not 0 <= waste_fraction <= 1:
        raise ValueError("Waste fraction must be between 0 and 1.")

    net_volume = length_m * width_m * thickness_m
    order_volume = net_volume * (1 + waste_fraction)
    return SlabEstimate(
        net_volume_m3=net_volume,
        order_volume_m3=order_volume,
        material_cost=order_volume * unit_price_per_m3,
    )


if __name__ == "__main__":
    estimate = estimate_slab(8.0, 5.0, 0.15, 125.0, waste_fraction=0.05)
    print(f"Net concrete volume: {estimate.net_volume_m3:.3f} m³")
    print(f"Order volume (+5%): {estimate.order_volume_m3:.3f} m³")
    print(f"Estimated material cost: {estimate.material_cost:.2f}")
