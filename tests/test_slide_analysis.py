from dataclasses import replace
import csv

import pytest

from qkd_pqc.analysis import slide_figures
from qkd_pqc.config import OutputConfig, QKDSweepConfig, load_config
from qkd_pqc.qkd import joint_sweep


@pytest.fixture
def small_config(tmp_path):
    config = load_config()
    return replace(
        config,
        qkd=replace(config.qkd, n_signals=500),
        qkd_sweep=QKDSweepConfig(repetitions=2),
        output=OutputConfig(tmp_path, tmp_path, tmp_path),
    )


def test_expected_qber_and_threshold_crossing():
    assert joint_sweep.expected_qber(1.0, 0.0) == pytest.approx(0.25)
    assert joint_sweep.expected_qber(0.0, 0.05) == pytest.approx(0.05)
    assert joint_sweep.eve_probability_at_qber(0.11, 0.0) == pytest.approx(0.44)
    crossing = joint_sweep.eve_probability_at_qber(0.11, 0.1)
    assert joint_sweep.expected_qber(crossing, 0.1) == pytest.approx(0.11)
    assert joint_sweep.eve_probability_at_qber(0.11, 0.2) is None


def test_secret_fraction_bound_vanishes_near_eleven_percent():
    assert slide_figures.secret_fraction_bound(0.0) == 1.0
    assert slide_figures.binary_entropy(0.5) == pytest.approx(1.0)
    assert slide_figures.secret_fraction_bound(0.1099) > 0.0
    assert slide_figures.secret_fraction_bound(0.1101) == 0.0
    assert slide_figures.secret_fraction_bound(0.75) == 0.0


def test_joint_sweep_covers_every_pair_with_unique_seeds(small_config, tmp_path):
    paths = joint_sweep.run_joint_eve_noise_sweep(small_config, tmp_path)
    rows = slide_figures.read_rows(tmp_path, "qkd_*.csv")

    pairs = (len(joint_sweep.JOINT_EVE_PROBABILITIES)
             * len(joint_sweep.JOINT_CHANNEL_ERROR_RATES))
    assert len(paths) == len(rows) == pairs * 2
    assert len({row["seed"] for row in rows}) == len(rows)
    summary = slide_figures.summarize_bb84(rows)
    assert len(summary) == pairs
    assert {value["runs"] for value in summary.values()} == {2}


def test_standalone_run_is_excluded_from_the_cohort():
    config = load_config()
    base = {"eve_probability": "0.0", "channel_error_rate": "0.01", "channel_loss_rate": "0.0"}
    rows = [{**base, "seed": "42"}, {**base, "seed": "112"}]

    assert slide_figures.drop_standalone_run(rows, config) == [rows[1]]


def _mlkem_rows():
    rows = []
    for operation, latencies in (("key_generation", (1, 5)), ("encapsulation", (2, 4)),
                                 ("decapsulation", (9, 3))):
        for iteration, latency in enumerate(latencies, start=1):
            rows.append({
                "run_id": "mlkem_test", "operation": operation, "iteration": str(iteration),
                "latency_us": str(latency), "public_key_bytes": "1184",
                "ciphertext_bytes": "1088", "shared_secret_bytes": "32",
            })
    return rows


def test_paired_total_adds_operations_of_the_same_iteration():
    stats = slide_figures.summarize_mlkem(list(reversed(_mlkem_rows())))

    # Iteration totals are 1+2+9=12 and 5+4+3=12, not the sum of the per-operation maxima.
    assert stats["paired_total"]["p95_us"] == 12
    assert stats["decapsulation"]["p95_us"] == 9
    assert stats["sizes"]["public_key_bytes"] == 1184


def test_mixed_mlkem_runs_are_rejected():
    rows = _mlkem_rows()
    rows[0] = {**rows[0], "run_id": "mlkem_other"}

    with pytest.raises(ValueError, match="exactly one"):
        slide_figures.summarize_mlkem(rows)


def test_figures_are_written_from_csv_rows(small_config, tmp_path):
    joint_sweep.run_joint_eve_noise_sweep(small_config, tmp_path / "joint")
    summary = slide_figures.summarize_bb84(
        slide_figures.read_rows(tmp_path / "joint", "qkd_*.csv")
    )
    outputs = [
        slide_figures.plot_qber_joint(summary, 0.11, tmp_path / "joint.png"),
        slide_figures.plot_secret_fraction(summary, 0.11, tmp_path / "fraction.png"),
        slide_figures.plot_mlkem_cdf(_mlkem_rows(), tmp_path / "cdf.png"),
        slide_figures.plot_mlkem_repeat(
            slide_figures.summarize_mlkem(_mlkem_rows()),
            slide_figures.summarize_mlkem(_mlkem_rows()),
            ("first", "second"), tmp_path / "repeat.png",
        ),
        slide_figures.plot_mlkem_latency(
            slide_figures.summarize_mlkem(_mlkem_rows()), tmp_path / "bar.png"
        ),
    ]

    assert all(path.stat().st_size > 0 for path in outputs)
