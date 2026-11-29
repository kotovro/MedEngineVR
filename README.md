# MedEngineVR

VR-тренажёр хирургии: симуляция человеческого тела в реальном времени, тактильная обратная связь,
перчатки. Сейчас — **этап исследования**: кода продукта нет, есть проверенные гипотезы, замеры и
инфраструктура сборки.

## Что уже есть

| Документ | О чём |
|---|---|
| [research/REPORT.md](research/REPORT.md) · [HTML](research/REPORT.html) | основной отчёт: движки, лицензии, статьи, замеры |
| [research/VR_PLATFORM.md](research/VR_PLATFORM.md) | где считать (шлем / ПК / облако), потоки, бюджет кадра, цена против кадавра |
| [research/MATRIX.md](research/MATRIX.md) | матрица: движок × перчатки × способ исполнения |
| [research/MUJOCO.md](research/MUJOCO.md) | что MuJoCo умеет/не умеет, зависимости, свой vs официальный Unity-плагин |
| [research/MEDPO.md](research/MEDPO.md) | регистрация как медицинское ПО в РФ: когда нужно и что потребуется |
| [research/COMPETITORS.md](research/COMPETITORS.md) | MEDVR (medvr.pro) и ASCLEPIA (СГМУ): продукты и стек |

## Главные числа

- **BioGears 8.2.0**: 7,89× real-time, 2,543 мс на шаг 0,02 с → 12,7 % кадра VR.
- **MuJoCo 4.0.1**: 0,041–0,077 мс на шаг для моделей с мышцами → < 1 % кадра.
- Лицензии проходят: Pulse, BioGears, MuJoCo, MyoSuite, OpenSim (Apache-2.0), PositionBasedDynamics (MIT).
  Не проходят: SOFA (LGPL-2.1), OpenCMISS (MPL/GPL/LGPL), HumMod (без лицензии).

## Сборка BioGears из исходников

```powershell
# из корня репозитория
.\tools\build-biogears.ps1
```

Скрипт ставит зависимости через vcpkg (`tools/vcpkg.json`: eigen3, xerces-c, dirent), качает
CodeSynthesis XSD 4.0 (`tools/get-xsd.ps1`), конфигурирует CMake с MSVC 2022 и собирает `bg-cli`.

Альтернатива без vcpkg — контейнер: `docker build -f docker/Dockerfile -t biogears:8.2 .`
(конфиг не проверялся, Docker Desktop не запускался).

## Структура

```
research/          отчёт, статьи, матрица, замеры, скрипты
  bench-biogears/  запуск BioGears + разбор лога
  bench-mujoco/    замер стоимости шага моделей с мышцами
  figures/         графики и схема архитектуры
tools/             vcpkg.json, conanfile.txt, скрипты сборки и XSD
docker/            Dockerfile + entrypoint для BioGears на Linux
build/             (gitignored) исходники и артефакты сборки
.tools/            (gitignored) сторонние бинарники: XSD
```

## Лицензии

Код репозитория — внутренний. Сторонние компоненты: BioGears (Apache-2.0), Pulse (Apache-2.0),
MuJoCo (Apache-2.0), MyoSuite/myo_sim (Apache-2.0). Полный разбор — в [REPORT.md, §2](research/REPORT.md).
