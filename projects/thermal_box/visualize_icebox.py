"""Generate Ice Box trajectory plots and a report-level benchmark comparison.

Run from the repository root:
    python projects/thermal_box/visualize_icebox.py --output-dir artifacts/icebox

Matplotlib is optional and is only required to create the PNG figure.
The CSV export uses the Python standard library.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from projects.thermal_box.icebox_benchmark import HOURLY_BENCHMARK, benchmark_summary
from projects.thermal_box.icebox_physical_model import IceBoxParameters, simulate_melting


def interpolate(values, target_s):
    """Linear interpolation of a sampled trajectory field at target seconds."""
    if target_s <= values[0][0]:
        return values[0][1]
    for (t0, y0), (t1, y1) in zip(values, values[1:]):
        if t0 <= target_s <= t1:
            if t1 == t0:
                return y1
            ratio = (target_s - t0) / (t1 - t0)
            return y0 + ratio * (y1 - y0)
    return values[-1][1]


def build_benchmark_comparison(trajectory):
    """Compare model remaining time with the report's hourly remaining-time row."""
    duration_s = trajectory[-1].elapsed_s
    melted = [(p.elapsed_s, p.melted_fraction) for p in trajectory]
    rows = []
    for item in HOURLY_BENCHMARK:
        elapsed_s = item.elapsed_hour * 3600.0
        fraction = interpolate(melted, elapsed_s)
        model_remaining_min = max(duration_s - elapsed_s, 0.0) / 60.0
        rows.append({
            "elapsed_hour": item.elapsed_hour,
            "model_melted_fraction": fraction,
            "report_board_melted_fraction": item.board_melted_fraction,
            "report_water_melted_fraction": item.water_melted_fraction,
            "model_remaining_min": model_remaining_min,
            "report_remaining_min": item.reported_real_remaining_min,
            "error_model_minus_report_min": model_remaining_min - item.reported_real_remaining_min,
        })
    errors = [row["error_model_minus_report_min"] for row in rows]
    mae = sum(abs(e) for e in errors) / len(errors)
    rmse = (sum(e * e for e in errors) / len(errors)) ** 0.5
    bias = sum(errors) / len(errors)
    return rows, {"mae_min": mae, "rmse_min": rmse, "bias_min": bias}


def write_csv(output_dir, trajectory, comparison):
    with (output_dir / "icebox_trajectory.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow([
            "elapsed_s", "elapsed_min", "ice_temperature_c", "melted_fraction",
            "remaining_ice_mass_kg", "cube_edge_m", "heat_flow_w", "phase",
        ])
        for p in trajectory:
            writer.writerow([
                f"{p.elapsed_s:.3f}", f"{p.elapsed_s / 60:.3f}",
                f"{p.ice_temperature_c:.5f}", f"{p.melted_fraction:.7f}",
                f"{p.remaining_ice_mass_kg:.7f}", f"{p.cube_edge_m:.7f}",
                f"{p.heat_flow_w:.6f}", p.phase,
            ])
    with (output_dir / "icebox_report_comparison.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(comparison[0]))
        writer.writeheader()
        writer.writerows(comparison)


def write_plot(output_dir, trajectory, comparison, metrics, params):
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise SystemExit(
            "PNG generation requires matplotlib. Install it with: "
            "python -m pip install matplotlib. CSV files were still generated."
        ) from exc

    hours = [p.elapsed_s / 3600.0 for p in trajectory]
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
    ax = axes[0, 0]
    ax.plot(hours, [p.ice_temperature_c for p in trajectory])
    ax.set(title="Ice temperature", xlabel="Elapsed time (h)", ylabel="Temperature (°C)")
    ax.grid(True, alpha=0.3)

    ax = axes[0, 1]
    ax.plot(hours, [100 * p.melted_fraction for p in trajectory])
    ax.set(title="Melted fraction", xlabel="Elapsed time (h)", ylabel="Melted ice (%)")
    ax.set_ylim(0, 100)
    ax.grid(True, alpha=0.3)

    ax = axes[1, 0]
    ax.plot(hours, [p.heat_flow_w for p in trajectory])
    ax.set(title="Heat flow into ice", xlabel="Elapsed time (h)", ylabel="Heat flow (W)")
    ax.grid(True, alpha=0.3)

    ax = axes[1, 1]
    x = [row["elapsed_hour"] for row in comparison]
    ax.plot(x, [row["model_remaining_min"] for row in comparison], marker="o",
            label="Physical model")
    ax.plot(x, [row["report_remaining_min"] for row in comparison], marker="s",
            label="Report benchmark")
    ax.set(title="Remaining-time comparison", xlabel="Elapsed time (h)",
           ylabel="Remaining time (min)")
    ax.grid(True, alpha=0.3)
    ax.legend()

    summary = benchmark_summary()
    fig.suptitle(
        "Ice Box — model trajectory and report-level comparison\n"
        f"Simulation: {params.ambient_temp_c:.1f} °C ambient, "
        f"{params.initial_ice_temp_c:.1f} °C initial ice | "
        f"MAE {metrics['mae_min']:.1f} min, RMSE {metrics['rmse_min']:.1f} min",
        fontsize=11,
    )
    fig.savefig(output_dir / "icebox_simulation.png", dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/icebox"))
    parser.add_argument("--sample-interval", type=float, default=300.0,
                        help="Trajectory sampling interval in seconds (default: 300).")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    # Match the report's section 8 comparison conditions, not the 20 °C base case.
    params = IceBoxParameters(ambient_temp_c=23.8, initial_ice_temp_c=-0.2)
    trajectory = simulate_melting(params, sample_interval_s=args.sample_interval)
    comparison, metrics = build_benchmark_comparison(trajectory)
    write_csv(args.output_dir, trajectory, comparison)
    write_plot(args.output_dir, trajectory, comparison, metrics, params)

    print(f"Modelled duration to 7 mm probe threshold: {trajectory[-1].elapsed_s / 60:.1f} min")
    print(f"Report benchmark MAE: {metrics['mae_min']:.1f} min")
    print(f"Report benchmark RMSE: {metrics['rmse_min']:.1f} min")
    print(f"Report benchmark bias: {metrics['bias_min']:.1f} min")
    print(f"Outputs written to: {args.output_dir}")


if __name__ == "__main__":
    main()
