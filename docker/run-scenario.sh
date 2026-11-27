#!/usr/bin/env bash
# Прогон одного сценария BioGears в контейнере и выгрузка результата в /out.
set -euo pipefail

SCENARIO="${SCENARIO:-Scenarios/AnesthesiaMachine/AnesthesiaInduction_Demo.xml}"
OUT_DIR="${OUT_DIR:-/out}"
mkdir -p "$OUT_DIR"

# bg-cli ищет данные относительно рабочего каталога; в образе это каталог сборки,
# куда CMake стейджит runtime-файлы.
find /opt/biogears-build -maxdepth 3 -type d -name Scenarios | head -n 1 > /tmp/scen_dir
SCEN_DIR="$(cat /tmp/scen_dir)"

if [ -z "$SCEN_DIR" ]; then
  echo "Не найден каталог Scenarios — проверьте стадию установки данных в сборке" >&2
  exit 1
fi

cd "$(dirname "$SCEN_DIR")"
echo "Рабочий каталог: $(pwd)"
./bg-cli Scenario "$SCENARIO" | tee "$OUT_DIR/bg-cli.log"

cp -f ./*.log "$OUT_DIR"/ 2>/dev/null || true
find . -name '*Results.csv' -exec cp -f {} "$OUT_DIR"/ \; 2>/dev/null || true

echo "Готово. Результаты в $OUT_DIR"
