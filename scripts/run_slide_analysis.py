"""Measure (or reuse) experiment CSVs, then draw the presentation figures from them.

Without ``--baseline-raw`` the default BB84 sweep and the ML-KEM benchmark are measured
into ``OUTPUT/raw/baseline``. The joint Eve/noise sweep is always measured into
``OUTPUT/raw/joint_eve_noise`` unless that directory already holds its CSV files.
"""

import argparse
import hashlib
import json
import logging
import os
from pathlib import Path
import subprocess

os.environ.setdefault("MPLBACKEND", "Agg")

from qkd_pqc.analysis import slide_figures as figures  # noqa: E402
from qkd_pqc.common.metadata import runtime_metadata  # noqa: E402
from qkd_pqc.config import load_config  # noqa: E402
from qkd_pqc.paths import PROJECT_ROOT, resolve_project_path  # noqa: E402
from qkd_pqc.pqc.mlkem_benchmark import run_mlkem_benchmark  # noqa: E402
from qkd_pqc.qkd.experiment import run_qkd_experiment  # noqa: E402
from qkd_pqc.qkd.joint_sweep import (  # noqa: E402
    eve_probability_at_qber,
    run_joint_eve_noise_sweep,
)


def _git_head() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, check=True,
            capture_output=True, text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def _hashes(paths) -> dict[str, str]:
    return {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in sorted(paths)}


def _keyed(summary) -> dict[str, dict[str, float]]:
    return {f"p={s[0]},e={s[1]},l={s[2]}": values for s, values in sorted(summary.items())}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", help="YAML configuration path (relative to project root)")
    parser.add_argument("--output", required=True, help="directory for raw data and figures")
    parser.add_argument("--baseline-raw",
                        help="existing directory with one sweep cohort and one ML-KEM run")
    parser.add_argument("--repeat-raw",
                        help="directory with a second ML-KEM run to compare against the first")
    parser.add_argument("--figures", help="directory for the PNG files (default: OUTPUT/figures)")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")

    try:
        config = load_config(args.config)
        output = resolve_project_path(args.output)
        if args.baseline_raw:
            baseline = resolve_project_path(args.baseline_raw)
        else:
            baseline = output / "raw" / "baseline"
            if baseline.exists():
                raise ValueError(f"{baseline} already exists; choose a new --output.")
            sweep_config = config.__class__(
                config.project, config.qkd, config.pqc,
                config.output.__class__(baseline, config.output.processed_data_dir,
                                        config.output.figures_dir),
                config.qkd_sweep,
            )
            print(f"Measured {len(run_qkd_experiment(sweep_config))} BB84 sweep trials")
            run_mlkem_benchmark(config.pqc, baseline)
            print("Measured ML-KEM-768")

        joint = output / "raw" / "joint_eve_noise"
        if not any(joint.glob("qkd_*.csv")):
            print(f"Measured {len(run_joint_eve_noise_sweep(config, joint))} joint trials")

        sweep_rows = figures.drop_standalone_run(
            figures.read_rows(baseline, "qkd_*.csv"), config
        )
        mlkem_rows = figures.read_rows(baseline, "mlkem_*.csv")
        sweep = figures.summarize_bb84(sweep_rows)
        joint_summary = figures.summarize_bb84(figures.read_rows(joint, "qkd_*.csv"))
        mlkem = figures.summarize_mlkem(mlkem_rows)

        target = resolve_project_path(args.figures) if args.figures else output / "figures"
        target.mkdir(parents=True, exist_ok=True)
        threshold = config.qkd.qber_threshold
        figures.plot_qber_eve(sweep, threshold, target / "bb84_qber_eve.png")
        figures.plot_qber_joint(joint_summary, threshold, target / "bb84_qber_eve_noise.png")
        figures.plot_secret_fraction(sweep, threshold, target / "bb84_secret_fraction.png")
        figures.plot_noise_loss(sweep, target / "bb84_noise_loss.png")
        figures.plot_loop_time(sweep, target / "bb84_loop_time.png")
        figures.plot_mlkem_latency(mlkem, target / "mlkem_latency.png")
        figures.plot_mlkem_cdf(mlkem_rows, target / "mlkem_cdf.png")

        repeat = None
        if args.repeat_raw:
            repeat_dir = resolve_project_path(args.repeat_raw)
            repeat_rows = figures.read_rows(repeat_dir, "mlkem_*.csv")
            repeat = figures.summarize_mlkem(repeat_rows)
            labels = tuple(
                f"Lượt {index} ({rows[0]['timestamp_utc'][8:10]}/{rows[0]['timestamp_utc'][5:7]})"
                for index, rows in enumerate((mlkem_rows, repeat_rows), start=1)
            )
            figures.plot_mlkem_repeat(mlkem, repeat, labels, target / "mlkem_repeat.png")

        report = {
            "git_head": _git_head(),
            "analysis_environment": runtime_metadata(),
            "baseline_raw": str(baseline.relative_to(PROJECT_ROOT))
            if baseline.is_relative_to(PROJECT_ROOT) else baseline.name,
            "measurement_environments": sorted({
                f"Python {r['python_version']} | {r['platform']}"
                for r in sweep_rows + mlkem_rows
            }),
            "bb84_sweep": _keyed(sweep),
            "bb84_joint": _keyed(joint_summary),
            "eve_probability_at_threshold": {
                str(noise): eve_probability_at_qber(threshold, noise)
                for noise in sorted({s[1] for s in joint_summary})
            },
            "secret_fraction_bound_at_measured_qber": {
                str(s[0]): figures.secret_fraction_bound(v["qber_mean"])
                for s, v in sorted(sweep.items()) if s[1] == 0 and s[2] == 0
            },
            "mlkem": mlkem,
            "mlkem_repeat": None if repeat is None else {
                "stats": repeat,
                "environment": sorted({
                    f"Python {r['python_version']} | {r['platform']}" for r in repeat_rows
                }),
                "sha256": _hashes(repeat_dir.glob("mlkem_*.csv")),
            },
            "input_sha256": {
                "baseline": _hashes(baseline.glob("*.csv")),
                "joint": _hashes(joint.glob("qkd_*.csv")),
            },
            "figure_sha256": _hashes(target.glob("*.png")),
        }
        (output / "summary.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )
    except (OSError, ValueError, RuntimeError) as exc:
        logging.error("Slide analysis failed: %s", exc)
        return 1
    print(f"Figures and summary written to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
