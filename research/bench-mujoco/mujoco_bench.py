"""MuJoCo 4.x: реальная скорость шага на биомеханических моделях с мышцами.

Модели берутся из пакета myo_sim 0.2.5 (Apache-2.0) и репозитория MyoSuite.
Цель — понять, сколько стоит один шаг mj_step для моделей с мышечными
актуаторами, и влезает ли слой биомеханики в кадр VR (90/120/240 Гц).

Запуск: python mujoco_bench.py <myosuite_repo> <myo_sim_pkg>
"""

import sys
import time
from pathlib import Path

import mujoco
import numpy as np

WARMUP = 200
STEPS = 2000


def bench(path: Path, label: str):
    model = mujoco.MjModel.from_xml_path(str(path))
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)

    for _ in range(WARMUP):
        mujoco.mj_step(model, data)

    samples = np.empty(STEPS)
    t_all = time.perf_counter()
    for i in range(STEPS):
        t0 = time.perf_counter()
        mujoco.mj_step(model, data)
        samples[i] = (time.perf_counter() - t0) * 1e3
    total = time.perf_counter() - t_all
    ms = total / STEPS * 1e3

    return dict(
        label=label, name=path.stem,
        nq=model.nq, nv=model.nv, nu=model.nu, nbody=model.nbody, nmesh=model.nmesh,
        ms=ms, hz=1000.0 / ms,
        p95=float(np.percentile(samples, 95)),
        b90=ms / (1000.0 / 90) * 100,
        b240=ms / (1000.0 / 240) * 100,
    )


def main():
    repo = Path(sys.argv[1])
    pkg = Path(sys.argv[2])
    mp = pkg / "models"

    candidates = [
        ("elbow 2dof/6 мышц", mp / "legacy/elbow/myoelbow_2dof6muscles.xml"),
        ("finger (myofinger)", mp / "legacy/finger/myofinger_v0.xml"),
        ("legs OSL", mp / "legacy/osl/myolegs_osl.xml"),
        ("hand (myohand)", repo / "myosuite/envs/myo/assets/hand/myohand_baoding.xml"),
        ("torso (myotorso)", repo / "myosuite/envs/myo/assets/torso/myotorso.xml"),
        ("arm (myoarm)", repo / "myosuite/envs/myo/assets/arm/myoarm.xml"),
    ]

    print(f"MuJoCo {mujoco.__version__}\n")
    rows = []
    for label, p in candidates:
        if not p.exists():
            print(f"SKIP  {label}: нет файла {p}")
            continue
        try:
            r = bench(p, label)
        except Exception as e:
            print(f"FAIL  {label}: {str(e).splitlines()[0][:120]}")
            continue
        rows.append(r)
        print(f"{label:22s} nq={r['nq']:4d} nv={r['nv']:4d} nu={r['nu']:4d} bodies={r['nbody']:4d} "
              f"ms/step={r['ms']:6.3f} -> {r['hz']:6.0f} Hz  p95={r['p95']:6.3f} ms  "
              f"@90Hz={r['b90']:5.1f}%  @240Hz={r['b240']:5.1f}%")

    if rows:
        print("\nRESULT " + " ".join(f"{r['name'].replace(' ', '_')}={r['hz']:.0f}Hz" for r in rows))


if __name__ == "__main__":
    main()
