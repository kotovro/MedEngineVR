"""Рисунки к отчёту: стоимость шага движков и схема петель реального времени.

Данные — из замеров на этой машине (см. bench-biogears/, bench-mujoco/):
  BioGears 8.2.0 : 2.543 мс на шаг 0.02 с (7.89x real-time)
  MuJoCo 4.0.1   : 0.041-0.077 мс на шаг для моделей с мышцами
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent
OUT.mkdir(exist_ok=True)

# --- 1. Стоимость одного шага (лог. шкала) -----------------------------------
data = [
    ("MuJoCo: кисть (39 мышц)", 0.041),
    ("MuJoCo: ноги+таз (56 мышц)", 0.057),
    ("MuJoCo: торс (216 мышц)", 0.064),
    ("MuJoCo: рука (63 мышцы)", 0.077),
    ("BioGears: физиология (шаг 0.02 с)", 2.543),
]
labels = [d[0] for d in data][::-1]
vals = [d[1] for d in data][::-1]
colors = ["#c44e52" if lab.startswith("BioGears") else "#4c72b0" for lab in labels]

fig, ax = plt.subplots(figsize=(8.6, 3.4), dpi=140)
bars = ax.barh(labels, vals, color=colors)
ax.set_xscale("log")
ax.set_xlim(0.03, 100)
ax.axvline(11.1, ls="--", lw=1, color="green", label="бюджет кадра 90 Гц = 11.1 мс")
ax.axvline(33.3, ls=":", lw=1, color="orange", label="бюджет кадра 30 Гц = 33.3 мс")
for b, v in zip(bars, vals):
    ax.text(v * 1.15, b.get_y() + b.get_height() / 2, f"{v:.3f} мс", va="center", fontsize=8)
ax.set_xlabel("стоимость одного шага, мс (лог. шкала)")
ax.set_title("Что стоит один шаг симуляции: физиология против биомеханики")
ax.grid(axis="x", alpha=0.3, which="both")
ax.legend(loc="lower right", fontsize=7.5, framealpha=0.9)
fig.tight_layout()
fig.savefig(OUT / "step_cost.png")
plt.close(fig)

# --- 2. Схема петель реального времени --------------------------------------
fig, ax = plt.subplots(figsize=(9.2, 4.6), dpi=140)
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")

def box(x, y, w, h, title, sub, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.2",
                                linewidth=1.2, edgecolor=color, facecolor=color + "22"))
    ax.text(x + w / 2, y + h - 3.2, title, ha="center", va="top", fontsize=9, fontweight="bold")
    ax.text(x + w / 2, y + h - 8.5, sub, ha="center", va="top", fontsize=7.6)

box(2, 62, 30, 26, "Гаптика (proxy-модель)", "1 000 Гц · отдельный поток\nконтакт палец↔инструмент, SDF", "#c44e52")
box(35, 62, 30, 26, "Биомеханика тела", "90–240 Гц · MuJoCo\nскелет + мышцы, поза рук", "#4c72b0")
box(68, 62, 30, 26, "Рендер / XR", "72–90 Гц · Unity + OpenXR\nстерео, интерполяция поз", "#55a868")

box(2, 30, 30, 22, "Мягкие ткани", "60–120 Гц · XPBD/FEM\nдеформация, резка, шов", "#8172b3")
box(35, 30, 30, 22, "Физиология", "50 Гц · BioGears/Pulse\nвитальные 10–20 Гц наружу", "#c44e52")
box(68, 30, 30, 22, "Перчатка", "события 30–60 Гц\nBLE/USB, локальный рендер", "#937860")

ax.annotate("", xy=(35, 73), xytext=(32, 73), arrowprops=dict(arrowstyle="<->", lw=1.2))
ax.annotate("", xy=(68, 73), xytext=(65, 73), arrowprops=dict(arrowstyle="<->", lw=1.2))

ax.text(50, 12, "Потоки данных: биомеханика → гаптика (точка и глубина контакта, жёсткость);\n"
                "биомеханика → физиология (нагрузка, боль, кровопотеря); физиология → рендер (витальные 10–20 Гц).\n"
                "Между петлями — только разделяемые состояния с временными метками, без синхронных ожиданий.",
        ha="center", va="center", fontsize=8, style="italic", color="#333333")
fig.tight_layout()
fig.savefig(OUT / "architecture.png")
plt.close(fig)

print("ok:", OUT)
