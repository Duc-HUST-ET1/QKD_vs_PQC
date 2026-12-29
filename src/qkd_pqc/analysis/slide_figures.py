"""Statistics and presentation figures computed only from measured CSV files."""

import csv
import math
from pathlib import Path
import statistics
from typing import Sequence

from qkd_pqc.config import ExperimentConfig
from qkd_pqc.qkd.joint_sweep import eve_probability_at_qber, expected_qber

OPERATIONS = ("key_generation", "encapsulation", "decapsulation")
OPERATION_LABELS = {
    "key_generation": "KeyGen",
    "encapsulation": "Encaps",
    "decapsulation": "Decaps",
}
RED, GREEN, BLUE, GOLD, GRAY = "#B21E27", "#2E7D5B", "#1F4E79", "#B7791F", "#6B7280"

Setting = tuple[float, float, float]  # (eve, noise, loss)


def read_rows(raw_dir: str | Path, pattern: str) -> list[dict[str, str]]:
    """Read every row of the CSV files matching ``pattern`` in ``raw_dir``."""
    paths = sorted(Path(raw_dir).glob(pattern))
    if not paths:
        raise FileNotFoundError(f"No {pattern} files in {raw_dir}")
    rows: list[dict[str, str]] = []
    for path in paths:
        with path.open(newline="", encoding="utf-8") as stream:
            rows.extend(csv.DictReader(stream))
    return rows


def _setting(row: dict[str, str]) -> Setting:
    return (
        float(row["eve_probability"]),
        float(row["channel_error_rate"]),
        float(row["channel_loss_rate"]),
    )


def drop_standalone_run(
    rows: Sequence[dict[str, str]], config: ExperimentConfig
) -> list[dict[str, str]]:
    """Remove the single ``run_qkd.py`` run that may sit beside a sweep cohort."""
    base = (config.qkd.eve_probability, config.qkd.channel_error_rate,
            config.qkd.channel_loss_rate)
    return [
        row for row in rows
        if not (int(row["seed"]) == config.project.random_seed and _setting(row) == base)
    ]


def summarize_bb84(rows: Sequence[dict[str, str]]) -> dict[Setting, dict[str, float]]:
    """Mean and sample SD of each BB84 metric per (Eve, noise, loss) setting."""
    groups: dict[Setting, list[dict[str, str]]] = {}
    seen: set[tuple[str, Setting]] = set()
    for row in rows:
        key = (row["seed"], _setting(row))
        if key in seen:  # a re-export of the same seeded trial is not a new observation
            continue
        seen.add(key)
        groups.setdefault(key[1], []).append(row)

    summary = {}
    for setting, runs in groups.items():
        qber = [float(r["qber"]) for r in runs if r["qber"]]
        sifted = [float(r["sifted_fraction"]) for r in runs]
        per_received = [
            int(r["sifted_bits"]) / int(r["received_signals"])
            for r in runs if int(r["received_signals"])
        ]
        elapsed = [float(r["simulation_elapsed_us"]) / 1000.0 for r in runs]
        summary[setting] = {
            "runs": len(runs),
            "qber_mean": statistics.fmean(qber) if qber else math.nan,
            "qber_sd": statistics.stdev(qber) if len(qber) > 1 else 0.0,
            "sifted_mean": statistics.fmean(sifted),
            "sifted_sd": statistics.stdev(sifted) if len(sifted) > 1 else 0.0,
            "sifted_per_received_mean": (
                statistics.fmean(per_received) if per_received else math.nan
            ),
            "loop_median_ms": statistics.median(elapsed),
        }
    return summary


def nearest_rank(values: Sequence[float], fraction: float) -> float:
    """Nearest-rank percentile of a non-empty sample."""
    if not values:
        raise ValueError("Cannot calculate a percentile from an empty list.")
    return sorted(values)[math.ceil(fraction * len(values)) - 1]


def mlkem_samples(rows: Sequence[dict[str, str]]) -> dict[str, list[float]]:
    """Latency per operation, ordered by iteration, for exactly one benchmark run."""
    if len({row["run_id"] for row in rows}) != 1:
        raise ValueError("Presentation figures expect exactly one ML-KEM run.")
    samples = {}
    for operation in OPERATIONS:
        chosen = sorted(
            (int(r["iteration"]), float(r["latency_us"]))
            for r in rows if r["operation"] == operation
        )
        if not chosen:
            raise ValueError(f"ML-KEM run has no samples for {operation}.")
        samples[operation] = [latency for _, latency in chosen]
    if len({len(values) for values in samples.values()}) != 1:
        raise ValueError("ML-KEM operations have different sample counts.")
    return samples


def summarize_mlkem(rows: Sequence[dict[str, str]]) -> dict[str, object]:
    """Per-operation statistics, the per-iteration total and the exchanged sizes."""
    samples = mlkem_samples(rows)
    result: dict[str, object] = {}
    for operation, values in samples.items():
        result[operation] = {
            "samples": len(values),
            "median_us": statistics.median(values),
            "p95_us": nearest_rank(values, 0.95),
            "p99_us": nearest_rank(values, 0.99),
            "over_100_us": sum(value > 100.0 for value in values),
        }
    totals = [sum(parts) for parts in zip(*(samples[name] for name in OPERATIONS))]
    result["paired_total"] = {
        "median_us": statistics.median(totals),
        "p95_us": nearest_rank(totals, 0.95),
        "p99_us": nearest_rank(totals, 0.99),
    }
    sizes = {}
    for column in ("public_key_bytes", "ciphertext_bytes", "shared_secret_bytes"):
        sizes[column] = sorted({int(r[column]) for r in rows if r[column]})[0]
    result["sizes"] = sizes
    return result


def binary_entropy(value: float) -> float:
    """Shannon entropy in bits of a Bernoulli variable."""
    if value <= 0.0 or value >= 1.0:
        return 0.0
    return -value * math.log2(value) - (1.0 - value) * math.log2(1.0 - value)


def secret_fraction_bound(qber: float) -> float:
    """Shor-Preskill asymptotic secret bits per sifted bit, ``1 - 2h(Q)``.

    A theoretical bound for ideal single-photon BB84 with one-way post-processing.
    The simulator performs neither error correction nor privacy amplification.
    """
    if qber >= 0.5:
        return 0.0
    return max(0.0, 1.0 - 2.0 * binary_entropy(qber))


def _comma(value: float, digits: int = 1) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def _new_figure(width: float, height: float, columns: int = 1):
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "font.size": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "legend.frameon": False,
    })
    return plt.subplots(1, columns, figsize=(width, height))


def _save(figure, path: Path) -> Path:
    import matplotlib.pyplot as plt

    figure.tight_layout()
    figure.savefig(path, dpi=220)
    plt.close(figure)
    return path


def _percent_axis(axis, *, x: bool = False) -> None:
    from matplotlib.ticker import FuncFormatter

    formatter = FuncFormatter(lambda value, _: f"{value:.0f}%")
    axis.yaxis.set_major_formatter(formatter)
    if x:
        axis.xaxis.set_major_formatter(formatter)


def plot_qber_eve(summary, threshold: float, path: Path) -> Path:
    """Measured QBER against interception probability (noise = loss = 0)."""
    points = sorted((s[0], v) for s, v in summary.items() if s[1] == 0 and s[2] == 0)
    x = [100 * p for p, _ in points]
    figure, axis = _new_figure(5.6, 3.7)
    axis.plot([0, 100], [0, 25], "--", color=GOLD, label="Kỳ vọng p/4")
    axis.errorbar(x, [100 * v["qber_mean"] for _, v in points],
                  yerr=[100 * v["qber_sd"] for _, v in points],
                  fmt="o", color=BLUE, capsize=3, label="Đo được (trung bình ± 1 SD)")
    axis.axhline(100 * threshold, color=RED, linewidth=1.2, linestyle=":")
    axis.text(100, 100 * threshold + 0.6, f"Ngưỡng minh họa {100 * threshold:.0f}%",
              color=RED, ha="right", fontsize=10)
    for probability, value in points:
        if probability in (0.5, 1.0):
            axis.annotate(f"{_comma(100 * value['qber_mean'], 2)}%",
                          (100 * probability, 100 * value["qber_mean"]),
                          textcoords="offset points", xytext=(-6, 8), ha="right", color=BLUE)
    axis.set_xlabel("Xác suất Eve chặn tín hiệu (p)")
    axis.set_ylabel("QBER")
    axis.set_ylim(-1, 28)
    _percent_axis(axis, x=True)
    axis.legend(loc="upper left")
    return _save(figure, path)


def plot_qber_joint(summary, threshold: float, path: Path) -> Path:
    """Measured QBER when interception and channel noise act together."""
    figure, axis = _new_figure(5.6, 3.9)
    noises = sorted({s[1] for s in summary})
    for noise, color, marker in zip(noises, (BLUE, GREEN, GOLD), ("o", "s", "^")):
        points = sorted((s[0], v) for s, v in summary.items() if s[1] == noise)
        axis.plot([0, 100], [100 * expected_qber(0, noise), 100 * expected_qber(1, noise)],
                  "--", color=color, linewidth=1)
        axis.errorbar([100 * p for p, _ in points],
                      [100 * v["qber_mean"] for _, v in points],
                      yerr=[100 * v["qber_sd"] for _, v in points],
                      fmt=marker, color=color, capsize=3,
                      label=f"Nhiễu e = {100 * noise:.0f}%")
        crossing = eve_probability_at_qber(threshold, noise)
        if crossing is not None:
            axis.plot([100 * crossing], [100 * threshold], "x", color=RED, markersize=9,
                      markeredgewidth=2)
    axis.axhline(100 * threshold, color=RED, linewidth=1.2, linestyle=":")
    axis.text(100, 100 * threshold - 1.7, f"Ngưỡng {100 * threshold:.0f}%",
              color=RED, ha="right", fontsize=10)
    axis.set_xlabel("Xác suất Eve chặn tín hiệu (p)")
    axis.set_ylabel("QBER")
    axis.set_ylim(-1, 33)
    _percent_axis(axis, x=True)
    axis.legend(loc="upper left", title="Điểm: đo được · Nét đứt: kỳ vọng")
    return _save(figure, path)


def plot_secret_fraction(summary, threshold: float, path: Path) -> Path:
    """Theoretical key fraction, evaluated at the QBER measured for each Eve setting."""
    figure, axis = _new_figure(5.6, 3.9)
    grid = [index / 2000 for index in range(301)]
    axis.plot([100 * q for q in grid], [100 * secret_fraction_bound(q) for q in grid],
              color=BLUE, label="Cận lý thuyết r = 1 − 2h(Q)")
    measured = sorted(
        (s[0], v["qber_mean"]) for s, v in summary.items()
        if s[1] == 0 and s[2] == 0 and v["qber_mean"] <= grid[-1]
    )
    axis.plot([100 * q for _, q in measured],
              [100 * secret_fraction_bound(q) for _, q in measured],
              "o", color=RED, markersize=7, label="Tại QBER đo được (không nhiễu)")
    for probability, qber in measured:
        fraction = secret_fraction_bound(qber)
        axis.annotate(f"p = {100 * probability:.0f}%: {100 * fraction:.0f}%",
                      (100 * qber, 100 * fraction), textcoords="offset points",
                      xytext=(7, 3 if fraction else 8), fontsize=10, color=RED)
    axis.axvline(100 * threshold, color=GRAY, linewidth=1, linestyle=":")
    axis.text(100 * threshold - 0.2, 62, f"Q = {100 * threshold:.0f}%", color=GRAY,
              ha="right", fontsize=10)
    axis.set_xlabel("QBER (Q)")
    axis.set_ylabel("Bit khóa bí mật / bit sifted")
    axis.set_xlim(-0.4, 15.4)
    axis.set_ylim(-4, 108)
    _percent_axis(axis, x=True)
    axis.legend(loc="upper right", fontsize=10)
    return _save(figure, path)


def plot_noise_loss(summary, path: Path) -> Path:
    """QBER under noise, and sifted fractions under loss."""
    noise = sorted((s[1], v) for s, v in summary.items() if s[0] == 0 and s[2] == 0)
    loss = sorted((s[2], v) for s, v in summary.items() if s[0] == 0 and s[1] == 0)
    figure, (left, right) = _new_figure(9.0, 3.3, columns=2)
    left.plot([0, 20], [0, 20], "--", color=GOLD, label="Kỳ vọng e")
    left.plot([100 * e for e, _ in noise], [100 * v["qber_mean"] for _, v in noise],
              "o", color=BLUE, label="Đo được")
    left.set_title("Chỉ có nhiễu: QBER tăng theo e", fontsize=12)
    left.set_xlabel("Xác suất lật bit (e)")
    left.set_ylabel("QBER")
    _percent_axis(left, x=True)
    left.legend(loc="upper left")
    x = [100 * value for value, _ in loss]
    right.plot(x, [100 * v["sifted_per_received_mean"] for _, v in loss],
               "s-", color=GREEN, label="Giữ / số NHẬN")
    right.plot(x, [100 * v["sifted_mean"] for _, v in loss],
               "o-", color=BLUE, label="Giữ / số GỬI")
    right.plot([0, 80], [50, 10], "--", color=GOLD, label="Kỳ vọng (1−l)/2")
    right.set_title("Chỉ mất tín hiệu: QBER vẫn bằng 0", fontsize=12)
    right.set_xlabel("Xác suất mất tín hiệu (l)")
    right.set_ylabel("Tỷ lệ bit giữ lại")
    right.set_ylim(0, 62)
    _percent_axis(right, x=True)
    right.legend(loc="lower left", fontsize=10)
    return _save(figure, path)


def plot_mlkem_latency(stats, path: Path) -> Path:
    """Median and p95 per ML-KEM operation."""
    figure, axis = _new_figure(5.6, 3.7)
    positions = range(len(OPERATIONS))
    for offset, key, color, label in ((-0.2, "median_us", BLUE, "Trung vị"),
                                      (0.2, "p95_us", GOLD, "p95")):
        values = [stats[name][key] for name in OPERATIONS]
        bars = axis.bar([p + offset for p in positions], values, width=0.4,
                        color=color, label=label)
        axis.bar_label(bars, labels=[_comma(v) for v in values], padding=2, fontsize=10)
    axis.set_xticks(list(positions), [OPERATION_LABELS[name] for name in OPERATIONS])
    axis.set_ylabel("Độ trễ (µs)")
    axis.set_ylim(0, 125)
    axis.grid(axis="x", visible=False)
    axis.legend(loc="upper left", ncols=2)
    return _save(figure, path)


def plot_mlkem_repeat(first, second, labels: tuple[str, str], path: Path) -> Path:
    """Median and p95 of two separate ML-KEM runs, side by side."""
    figure, axes = _new_figure(9.0, 3.3, columns=2)
    positions = range(len(OPERATIONS))
    top = 1.3 * max(run[name]["p95_us"] for run in (first, second) for name in OPERATIONS)
    for axis, key, title in zip(axes, ("median_us", "p95_us"), ("Trung vị", "p95")):
        for offset, run, color, label in ((-0.2, first, BLUE, labels[0]),
                                          (0.2, second, GRAY, labels[1])):
            values = [run[name][key] for name in OPERATIONS]
            bars = axis.bar([p + offset for p in positions], values, width=0.4,
                            color=color, label=label)
            axis.bar_label(bars, labels=[_comma(v, 0) for v in values], padding=2, fontsize=10)
        axis.set_xticks(list(positions), [OPERATION_LABELS[name] for name in OPERATIONS])
        axis.set_title(title, fontsize=12)
        axis.set_ylim(0, top)
        axis.grid(axis="x", visible=False)
    axes[0].set_ylabel("Độ trễ (µs)")
    axes[0].legend(loc="upper left", fontsize=10)
    return _save(figure, path)


def plot_mlkem_cdf(rows: Sequence[dict[str, str]], path: Path) -> Path:
    """Empirical latency CDF with a zoomed tail."""
    samples = mlkem_samples(rows)
    figure, (full, tail) = _new_figure(9.0, 3.3, columns=2)
    for name, color, style in zip(OPERATIONS, (BLUE, GOLD, GREEN), ("-", "--", "-.")):
        ordered = sorted(samples[name])
        cumulative = [100 * (i + 1) / len(ordered) for i in range(len(ordered))]
        for axis in (full, tail):
            axis.step(ordered, cumulative, where="post", color=color, linestyle=style,
                      label=OPERATION_LABELS[name])
    full.set_title("Toàn bộ phân bố", fontsize=12)
    full.set_ylabel("Tỷ lệ tích lũy")
    full.set_ylim(0, 102)
    full.legend(loc="lower right")
    tail.set_title("Phóng to phần đuôi (từ 90%)", fontsize=12)
    tail.set_ylim(90, 100.3)
    for axis in (full, tail):
        axis.set_xlabel("Độ trễ (µs)")
        _percent_axis(axis)
    return _save(figure, path)


def plot_loop_time(summary, path: Path) -> Path:
    """Median Python loop time of every one-factor setting (backup figure)."""
    labels, values = [], []
    for setting in sorted(summary, key=lambda s: (s[1] > 0 or s[2] > 0, s[2] > 0, s)):
        probability, noise, loss = setting
        if probability:
            labels.append(f"p={_comma(probability, 2)}")
        elif noise:
            labels.append(f"e={_comma(noise, 2)}")
        elif loss:
            labels.append(f"l={_comma(loss, 2)}")
        else:
            labels.append("đối chứng")
        values.append(summary[setting]["loop_median_ms"])
    figure, axis = _new_figure(9.0, 3.6)
    bars = axis.bar(range(len(values)), values, color=BLUE)
    axis.bar_label(bars, labels=[_comma(v, 0) for v in values], padding=2, fontsize=9)
    axis.set_xticks(range(len(values)), labels, rotation=40, ha="right", fontsize=10)
    axis.set_ylabel("Trung vị (ms)")
    axis.set_ylim(0, max(values) * 1.15)
    axis.grid(axis="x", visible=False)
    return _save(figure, path)
