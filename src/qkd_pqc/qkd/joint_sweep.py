"""Sweep Eve interception and channel noise together.

The independent sweeps in :mod:`qkd_pqc.qkd.experiment` vary one factor at a time. This
sweep varies both, to show that one observed QBER can come from different causes.
"""

from dataclasses import replace
from pathlib import Path

from qkd_pqc.config import ExperimentConfig
from qkd_pqc.qkd.bb84_simulator import simulate_bb84, write_bb84_result

JOINT_EVE_PROBABILITIES = (0.0, 0.25, 0.5, 0.75, 1.0)
JOINT_CHANNEL_ERROR_RATES = (0.0, 0.05, 0.1)
JOINT_SEED_OFFSET = 1000


def expected_qber(eve_probability: float, channel_error_rate: float) -> float:
    """Model expectation when a bit flip follows intercept-resend independently."""
    return channel_error_rate + (1.0 - 2.0 * channel_error_rate) * eve_probability / 4.0


def eve_probability_at_qber(qber: float, channel_error_rate: float) -> float | None:
    """Interception probability whose expected QBER equals ``qber``, if one exists."""
    if channel_error_rate == 0.5:
        return None
    probability = 4.0 * (qber - channel_error_rate) / (1.0 - 2.0 * channel_error_rate)
    return probability if 0.0 <= probability <= 1.0 else None


def run_joint_eve_noise_sweep(config: ExperimentConfig, output_dir: str | Path) -> list[Path]:
    """Write one CSV per trial for every (Eve, noise) pair, with no channel loss.

    Seeds start at ``random_seed + JOINT_SEED_OFFSET`` so no trial repeats a seed of the
    default one-factor sweeps.
    """
    repetitions = config.qkd_sweep.repetitions
    seed = config.project.random_seed + JOINT_SEED_OFFSET
    paths: list[Path] = []
    for noise in JOINT_CHANNEL_ERROR_RATES:
        for probability in JOINT_EVE_PROBABILITIES:
            run_config = replace(
                config.qkd,
                eve_probability=probability,
                channel_error_rate=noise,
                channel_loss_rate=0.0,
            )
            for _ in range(repetitions):
                result = simulate_bb84(run_config, seed=seed)
                paths.append(write_bb84_result(result, output_dir))
                seed += 1
    return paths
