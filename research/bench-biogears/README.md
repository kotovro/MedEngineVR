# BioGears 8.2.0 — запуск, сборка из исходников и замер

Каталог содержит всё, чтобы повторить замер «сколько стоит физиология в реальном времени»
и собрать BioGears самому.

## Файлы

| Файл | Назначение |
|---|---|
| `bench.cpp` | мост-прототип на C++: `LoadState` + шаги, меряет мс/шаг и долю кадра |
| `parse_log.py` | разбор лога `bg-cli` → real-time factor, мс/шаг, график |
| `rtf_anesthesia.csv` | сырые данные прогона сценария (77 окон по 60 с) |
| `CMakeLists.txt` | сборка `bench.cpp` (пути задаются, см. ниже) |

## 1. Готовые бинарники (без прав администратора)

Установщик — NSIS, при тихом запуске требует UAC. Payload распаковывается 7-Zip:

```powershell
& "C:\Program Files\7-Zip\7z.exe" x Biogears-8.2.0-win64-Release.exe -oBG -y
cd BG\bin
.\bg-cli.exe Scenario .\Scenarios\AnesthesiaMachine\AnesthesiaInduction_Demo.xml
python parse_log.py .\Scenarios\AnesthesiaMachine\AnesthesiaInduction_Demo.log --png rtf.png
```

Результат: **7,89× real-time**, 2,543 мс/шаг, 12,7 % кадра 90 Гц.

## 2. Сборка из исходников

```powershell
# из корня репозитория
.\tools\build-biogears.ps1
```

Скрипт: vcpkg (`eigen3`, `xerces-c`, `dirent`) → CodeSynthesis XSD 4.0 → CMake (VS 2022) → `bg-cli`.
Время на Ryzen 7 8700F: 2 мин vcpkg (кэш) + 25 с configure + ~11 мин сборки.

## 3. Мост на C++ (то, что потом обернётся в P/Invoke для Unity)

Заголовки и либы берутся из дерева сборки:

```
build/biogears-src/projects/biogears/libBiogears/include
build/biogears-src/projects/biogears/libCDM/include
build/biogears-src/projects/biogears/libIO/include
build/biogears-src/projects/biogears-common/include
build/biogears-build/projects/biogears/generated/Release     <- сгенерированные по XSD .hxx
build/biogears-build/outputs/Release/lib
```

```powershell
cl /std:c++20 /EHsc /MD /O2 /I... bench.cpp /link /LIBPATH:...\lib biogears.lib biogears_cdm.lib biogears_io.lib libbiogears_common_st.lib
```

Запуск — из каталога с данными (`states/`, `Scenarios/`, `xsd/`, `BioGearsConfiguration.xml`):

```powershell
.\bg_bench.exe states/Male@0s.xml 3000 bench.log
```

Результат против релизных DLL 8.2.0: **8,44× real-time**, 2,528 мс/шаг (p95 3,6 мс), `LoadState` **228 мс**.

## Важно

- **Trunk не использовать.** Тот же harness против DLL, собранных из trunk, падает с `0xC0000374`
  (heap corruption). Для продукта — тег 8.2.0 или стабильная ветка.
- Бинарный SDK (installer) **не годится** для компиляции клиента: в нём нет сгенерированных
  `biogears/schema/**/*.hxx`. Нужна сборка из исходников (она их генерирует, 522 файла).
- Заголовки требуют **C++20** (`/std:c++20`), иначе падают на концептах в `cdm/Macros.h`.
