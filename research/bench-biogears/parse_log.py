"""Разбор лога BioGears bg-cli -> метрики реального времени.

bg-cli пишет в <scenario>.log строки вида:
    2026-11-27 23:39 <INFO>  [1h2m58s] Current Time is 3780s, it took 9.031s to simulate the past 60s

Из них считается real-time factor (сколько секунд физиологии за секунду
настенных часов), стоимость шага 0.02 с и бюджет кадра.

Запуск: python parse_biogears_log.py <путь к .log> [--csv out.csv] [--png chart.png]
"""

import argparse
import re
from pathlib import Path

import numpy as np

LINE = re.compile(
    r"Current Time is (?P<sim>[\d.]+)s, it took (?P<wall>[\d.]+)s to simulate the past (?P<chunk>[\d.]+)s"
)


def parse(log_path: Path):
    sim, wall = [], []
    for line in log_path.read_text(errors="ignore").splitlines():
        m = LINE.search(line)
        if m:
            sim.append(float(m.group("sim")))
            wall.append(float(m.group("wall")))
    return np.array(sim), np.array(wall)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log")
    ap.add_argument("--csv")
    ap.add_argument("--png")
    args = ap.parse_args()

    sim, wall = parse(Path(args.log))
    if len(sim) == 0:
        raise SystemExit("в логе нет строк 'Current Time is ...'")

    # каждый замер — окно в 60 с симуляции
    rtf = 60.0 / wall
    per_step = wall / (60.0 / 0.02) * 1000.0  # мс на шаг 0.02 с

    print(f"окон: {len(sim)}   симуляция: {sim[-1]:.0f} с   стена: {wall.sum():.0f} с")
    print(f"real-time factor: mean {rtf.mean():.2f}x  min {rtf.min():.2f}x  max {rtf.max():.2f}x")
    print(f"мс/шаг (0.02 с): mean {per_step.mean():.3f}  p95 {np.percentile(per_step, 95):.3f}  max {per_step.max():.3f}")
    print(f"устойчивая частота: {1000.0 / per_step.mean():.0f} шагов/с")
    for fps in (30, 72, 90):
        print(f"  @ {fps} FPS: {per_step.mean() * (1 / fps) / 0.02:.2f} мс/кадр "
              f"= {per_step.mean() * (1 / fps) / 0.02 / (1000 / fps) * 100:.1f}% бюджета кадра")

    if args.csv:
        np.savetxt(args.csv, np.c_[sim, wall, rtf], delimiter=",",
                   header="sim_time_s,wall_s,rtf", comments="")
        print("csv:", args.csv)

    if args.png:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(figsize=(9, 3.5), dpi=130)
        ax.plot(sim, rtf, lw=1.2, color="#1f77b4")
        ax.axhline(rtf.mean(), ls="--", lw=0.8, color="gray",
                   label=f"среднее {rtf.mean():.2f}x")
        ax.set_xlabel("время симуляции, с")
        ax.set_ylabel("real-time factor, ×")
        ax.set_title("BioGears 8.2.0: скорость симуляции физиологии (bg-cli, 1 поток)")
        ax.grid(alpha=0.3)
        ax.legend(loc="lower right", fontsize=8)
        fig.tight_layout()
        fig.savefig(args.png)
        print("png:", args.png)


if __name__ == "__main__":
    main()
