"""Physics-based Ice Box model following the report's section 4 network.

This is a quasi-steady resistance-network model with lumped ice, a warming
phase, and a shrinking-cube melting phase. It is an engineering estimate, not
a CFD model or an independently validated prediction.
"""
from dataclasses import dataclass
from math import isfinite

from engineering_iot._validation import require_finite_number

# Allow small rounding differences between measured mass and ideal cube geometry.
MASS_GEOMETRY_RELATIVE_TOLERANCE = 0.02


@dataclass(frozen=True)
class IceBoxParameters:
    ambient_temp_c: float = 20.0
    initial_ice_temp_c: float = -18.0
    ice_mass_kg: float = 0.1146
    initial_edge_m: float = 0.05
    ice_density_kg_m3: float = 917.0
    wall_resistance_k_w: float = 2.15
    wall_to_air_resistance_k_w: float = 2.59
    internal_radiation_h_w_m2k: float = 4.8
    air_conductivity_w_mk: float = 0.0257
    air_kinematic_viscosity_m2_s: float = 15.0e-6
    air_thermal_diffusivity_m2_s: float = 21.5e-6
    air_prandtl: float = 0.70
    air_beta_k_inv: float = 1.0 / 293.0
    convection_delta_t_k: float = 12.8
    ice_specific_heat_j_kgk: float = 2100.0
    latent_heat_j_kg: float = 334000.0
    end_probe_edge_m: float = 0.007
    confirmation_time_s: float = 180.0
    ice_side_correction: float = 1.0
    wall_correction: float = 1.0

    def validate(self):
        # Validate types before arithmetic: bool is a Real in Python, but is
        # never a meaningful physical parameter. Normalize failures to ValueError.
        for name, value in self.__dict__.items():
            require_finite_number(value, name)
        if self.ambient_temp_c <= 0:
            raise ValueError("ambient_temp_c must be above 0 °C for this melting model")
        if self.initial_ice_temp_c > 0:
            raise ValueError("initial_ice_temp_c must not exceed 0 °C")
        for name in ("ice_mass_kg", "initial_edge_m", "air_conductivity_w_mk",
                     "ice_density_kg_m3", "air_kinematic_viscosity_m2_s",
                     "air_thermal_diffusivity_m2_s", "air_prandtl", "air_beta_k_inv",
                     "convection_delta_t_k", "ice_specific_heat_j_kgk",
                     "latent_heat_j_kg", "end_probe_edge_m"):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} must be positive")
        if self.end_probe_edge_m >= self.initial_edge_m:
            raise ValueError("end_probe_edge_m must be smaller than initial_edge_m")
        try:
            geometric_mass = self.ice_density_kg_m3 * self.initial_edge_m**3
        except OverflowError as exc:
            raise ValueError("ice geometry produces an unrepresentable mass") from exc
        if not isfinite(geometric_mass) or geometric_mass <= 0:
            raise ValueError("ice geometry produces an unrepresentable mass")
        relative_mass_error = abs(self.ice_mass_kg - geometric_mass) / geometric_mass
        if relative_mass_error > MASS_GEOMETRY_RELATIVE_TOLERANCE:
            raise ValueError(
                "ice_mass_kg is inconsistent with initial_edge_m and "
                "ice_density_kg_m3 "
                f"(tolerance: {MASS_GEOMETRY_RELATIVE_TOLERANCE:.0%})."
            )
        if self.wall_resistance_k_w < 0 or self.wall_to_air_resistance_k_w < 0:
            raise ValueError("wall resistances must be non-negative")
        if self.internal_radiation_h_w_m2k < 0 or self.confirmation_time_s < 0:
            raise ValueError("radiation coefficient and confirmation time must be non-negative")
        if self.ice_side_correction <= 0 or self.wall_correction <= 0:
            raise ValueError("correction factors must be positive")

@dataclass(frozen=True)
class IceBoxPrediction:
    convection_coefficient_w_m2k: float
    initial_ice_resistance_k_w: float
    initial_total_resistance_k_w: float
    initial_heat_flow_w: float
    warming_time_s: float
    melting_time_s: float
    confirmation_time_s: float
    total_time_s: float


def cube_area_m2(edge_m: float) -> float:
    edge_m = require_finite_number(edge_m, "edge_m")
    if edge_m <= 0:
        raise ValueError("edge_m must be finite and positive")
    try:
        area = 6.0 * edge_m**2
    except OverflowError as exc:
        raise ValueError("cube area is not representable") from exc
    if not isfinite(area):
        raise ValueError("cube area is not representable")
    return area


def churchill_chu_cube_h(params: IceBoxParameters, edge_m: float) -> float:
    """Churchill–Chu natural-convection estimate used by the project report."""
    params.validate()
    edge_m = require_finite_number(edge_m, "edge_m")
    if edge_m <= 0:
        raise ValueError("edge_m must be finite and positive")
    try:
        ra = (9.81 * params.air_beta_k_inv * params.convection_delta_t_k * edge_m**3 /
              (params.air_kinematic_viscosity_m2_s * params.air_thermal_diffusivity_m2_s))
        pr_factor = (1.0 + (0.492 / params.air_prandtl)**(9.0 / 16.0))**(8.0 / 27.0)
        nu = (0.825 + 0.387 * ra**(1.0 / 6.0) / pr_factor)**2
        coefficient = nu * params.air_conductivity_w_mk / edge_m
    except (OverflowError, ZeroDivisionError) as exc:
        raise ValueError("natural-convection calculation is not representable") from exc
    if not isfinite(coefficient) or coefficient <= 0:
        raise ValueError("natural-convection coefficient is not representable")
    return coefficient


def ice_side_resistance_k_w(params: IceBoxParameters, edge_m: float) -> float:
    """Parallel combination of wall-air-ice convection and wall-ice radiation."""
    area = cube_area_m2(edge_m)
    h_conv = churchill_chu_cube_h(params, edge_m)
    r_conv = params.wall_to_air_resistance_k_w + 1.0 / (h_conv * area)
    g_rad = params.internal_radiation_h_w_m2k * area
    conductance = 1.0 / r_conv + g_rad
    if conductance <= 0:
        raise ValueError("ice-side conductance must be positive")
    return 1.0 / conductance


def predict_melting_time(params: IceBoxParameters, steps: int = 20000) -> IceBoxPrediction:
    """Predict warm-up, melting to the 7 mm probe threshold, and confirmation.

    The melt integral is evaluated numerically over remaining ice fraction.
    Ambient-to-ice temperature difference is approximated by ambient_temp_c
    during phase B, as in the report's remaining-time expression.
    """
    params.validate()
    if isinstance(steps, bool) or not isinstance(steps, int) or steps < 100:
        raise ValueError("steps must be an integer >= 100")
    a0 = params.initial_edge_m
    r_i0 = ice_side_resistance_k_w(params, a0)
    r_tot0 = params.wall_resistance_k_w + r_i0
    h0 = churchill_chu_cube_h(params, a0)
    q0 = params.ambient_temp_c / r_tot0

    # Phase A: sensible heating, using the report's mean driving-temperature
    # approximation (ambient - half the initial ice-to-zero temperature rise).
    sensible_energy = (params.ice_mass_kg * params.ice_specific_heat_j_kgk *
                       abs(params.initial_ice_temp_c))
    mean_delta_t = params.ambient_temp_c - 0.5 * params.initial_ice_temp_c
    q_warm = mean_delta_t / r_tot0
    warming_time = sensible_energy / q_warm if sensible_energy else 0.0

    s_end = (params.end_probe_edge_m / a0)**3
    ds = (1.0 - s_end) / steps
    melt_time = 0.0
    for i in range(steps):
        # Midpoint integration of R_i(a0*s^(1/3)) over remaining fraction s.
        s = 1.0 - (i + 0.5) * ds
        edge = a0 * s**(1.0 / 3.0)
        resistance = (params.wall_correction * params.wall_resistance_k_w +
                      params.ice_side_correction * ice_side_resistance_k_w(params, edge))
        melt_time += (params.ice_mass_kg * params.latent_heat_j_kg /
                      params.ambient_temp_c) * resistance * ds

    total = warming_time + melt_time + params.confirmation_time_s
    return IceBoxPrediction(h0, r_i0, r_tot0, q0, warming_time, melt_time,
                            params.confirmation_time_s, total)


@dataclass(frozen=True)
class IceBoxTimePoint:
    """One point in the predicted physical melt trajectory."""
    elapsed_s: float
    ice_temperature_c: float
    melted_fraction: float
    remaining_ice_mass_kg: float
    cube_edge_m: float
    heat_flow_w: float
    phase: str


def simulate_melting(
    params: IceBoxParameters,
    sample_interval_s: float = 300.0,
    integration_step_s: float = 2.0,
) -> tuple[IceBoxTimePoint, ...]:
    """Return a sampled warm-up and melting trajectory.

    Sensible heating uses a lumped ice energy balance and the initial
    resistance. During melting, the shrinking-cube resistance is recalculated
    at each integration step. The ambient-to-ice driving difference is held
    at ambient_temp_c during phase B, matching the report's simplified
    melting-time expression.
    """
    params.validate()
    sample_interval_s = require_finite_number(sample_interval_s, "sample_interval_s")
    integration_step_s = require_finite_number(integration_step_s, "integration_step_s")
    if sample_interval_s <= 0:
        raise ValueError("sample_interval_s must be finite and positive")
    if integration_step_s <= 0:
        raise ValueError("integration_step_s must be finite and positive")

    a0 = params.initial_edge_m
    end_fraction = (params.end_probe_edge_m / a0) ** 3
    r_initial = (params.wall_correction * params.wall_resistance_k_w +
                 params.ice_side_correction * ice_side_resistance_k_w(params, a0))
    t_ice = params.initial_ice_temp_c
    melted = 0.0
    elapsed = 0.0
    next_sample = 0.0
    points = []

    def point(phase):
        remaining = max(0.0, 1.0 - melted)
        edge = a0 * remaining ** (1.0 / 3.0) if remaining > 0 else 0.0
        resistance = (params.wall_correction * params.wall_resistance_k_w +
                      params.ice_side_correction *
                      ice_side_resistance_k_w(params, max(edge, params.end_probe_edge_m)))
        if phase == "warming":
            flux = max((params.ambient_temp_c - t_ice) / resistance, 0.0)
        elif phase == "confirmation":
            flux = 0.0
        else:
            flux = params.ambient_temp_c / resistance
        return IceBoxTimePoint(elapsed, t_ice, melted,
                               params.ice_mass_kg * remaining, edge, flux, phase)

    points.append(point("warming" if t_ice < 0 else "melting"))
    while t_ice < 0:
        resistance = r_initial
        flux = max((params.ambient_temp_c - t_ice) / resistance, 0.0)
        if flux <= 0:
            raise ValueError("warming heat flow must be positive")
        time_to_zero = (-t_ice * params.ice_mass_kg *
                        params.ice_specific_heat_j_kgk) / flux
        dt = min(integration_step_s, time_to_zero)
        energy = flux * dt
        t_ice = min(0.0, t_ice + energy /
                    (params.ice_mass_kg * params.ice_specific_heat_j_kgk))
        elapsed += dt
        if elapsed >= next_sample + sample_interval_s or t_ice == 0.0:
            points.append(point("warming" if t_ice < 0 else "melting"))
            next_sample = elapsed

    while melted < 1.0 - end_fraction:
        remaining = 1.0 - melted
        edge = a0 * remaining ** (1.0 / 3.0)
        resistance = (params.wall_correction * params.wall_resistance_k_w +
                      params.ice_side_correction * ice_side_resistance_k_w(params, edge))
        flux = params.ambient_temp_c / resistance
        if flux <= 0:
            raise ValueError("melting heat flow must be positive")
        remaining_to_threshold = (1.0 - end_fraction) - melted
        time_to_threshold = (remaining_to_threshold * params.ice_mass_kg *
                             params.latent_heat_j_kg) / flux
        dt = min(integration_step_s, time_to_threshold)
        dm_fraction = flux * dt / (
            params.ice_mass_kg * params.latent_heat_j_kg)
        melted = min(1.0 - end_fraction, melted + dm_fraction)
        elapsed += dt
        if elapsed >= next_sample + sample_interval_s or melted >= 1.0 - end_fraction:
            points.append(point("melting"))
            next_sample = elapsed

    # The prediction includes a separate end-confirmation interval. Keep the
    # trajectory duration consistent with that definition without melting
    # additional ice during the confirmation window.
    if params.confirmation_time_s > 0:
        elapsed += params.confirmation_time_s
        points.append(point("confirmation"))

    return tuple(points)
