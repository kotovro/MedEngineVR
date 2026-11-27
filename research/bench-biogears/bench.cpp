// BioGears 8.2.0 — real-time benchmark harness (research-only)
//
// Зачем: измерить, сколько реально стоит один шаг физиологии и влезает ли
// движок в бюджет кадра VR-приложения (30 / 72 / 90 FPS) при вызове
// "один advance на кадр" — тот паттерн, который BioGears сам рекомендует
// для интеграции с игровым/Unreal-циклом.
//
// Сборка: см. README.md (CMake + MSVC 2022 + SDK BioGears 8.2.0).
// Запуск:  bg_bench.exe <state.xml> <steps> [log]
//          рабочий каталог должен быть <SDK>/bin (там лежат XML-данные).

#include <cassert>
#include <biogears/engine/Controller/BioGearsEngine.h>
#include <biogears/cdm/engine/PhysiologyEngine.h>
#include <biogears/cdm/system/physiology/SECardiovascularSystem.h>
#include <biogears/cdm/system/physiology/SERespiratorySystem.h>

#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <memory>
#include <string>
#include <vector>

using Clock = std::chrono::steady_clock;

static double ms_since(const Clock::time_point& a)
{
  return std::chrono::duration<double, std::milli>(Clock::now() - a).count();
}

static double pct(std::vector<double> v, double p)
{
  if (v.empty())
    return 0.0;
  std::sort(v.begin(), v.end());
  size_t i = static_cast<size_t>(p * (v.size() - 1));
  return v[i];
}

int main(int argc, char** argv)
{
  const std::string state = (argc > 1) ? argv[1] : "states/Male@0s.xml";
  const int steps = (argc > 2) ? std::atoi(argv[2]) : 5000;
  const std::string log = (argc > 3) ? argv[3] : "bench.log";

  auto t0 = Clock::now();
  auto engine = std::make_unique<biogears::BioGearsEngine>(log);
  const double t_ctor = ms_since(t0);

  t0 = Clock::now();
  const bool ok = engine->LoadState(state);
  const double t_load = ms_since(t0);
  if (!ok) {
    std::printf("LoadState failed: %s\n", state.c_str());
    return 1;
  }

  const double dt = engine->GetTimeStep(biogears::TimeUnit::s);
  const double sim_start = engine->GetSimulationTime(biogears::TimeUnit::s);

  // Прогрев: JIT/кэш/первый проход систем.
  for (int i = 0; i < 200; ++i)
    engine->AdvanceModelTime();

  std::vector<double> per;
  per.reserve(static_cast<size_t>(steps));
  t0 = Clock::now();
  for (int i = 0; i < steps; ++i) {
    const auto a = Clock::now();
    engine->AdvanceModelTime();
    per.push_back(std::chrono::duration<double, std::milli>(Clock::now() - a).count());
  }
  const double t_total = ms_since(t0);

  const double sim_end = engine->GetSimulationTime(biogears::TimeUnit::s);
  const double sim_s = sim_end - sim_start;
  const double rtf = (t_total > 0) ? (sim_s / (t_total / 1000.0)) : 0.0;

  double sum = 0;
  for (double v : per)
    sum += v;
  const double mean = sum / per.size();

  // Бюджет на кадр: сколько симуляции нужно на 1 кадр при заданном FPS.
  auto frame_cost = [&](double fps) { return mean * ((1.0 / fps) / dt); };

  std::printf("\n=== BioGears 8.2.0 — real-time benchmark ===\n");
  std::printf("state            : %s\n", state.c_str());
  std::printf("engine ctor      : %8.2f ms\n", t_ctor);
  std::printf("LoadState        : %8.2f ms   (предвычисленное состояние)\n", t_load);
  std::printf("time step        : %8.4f s    (%.1f Hz)\n", dt, 1.0 / dt);
  std::printf("steps            : %8d\n", steps);
  std::printf("simulated        : %8.2f s\n", sim_s);
  std::printf("wall clock       : %8.2f s\n", t_total / 1000.0);
  std::printf("real-time factor : %8.2f x\n", rtf);
  std::printf("ms / step        : mean %6.3f  median %6.3f  p95 %6.3f  max %6.3f\n",
              mean, pct(per, 0.50), pct(per, 0.95), pct(per, 1.0));
  std::printf("max step rate    : %8.1f Hz (если крутить движок без пауз)\n", 1000.0 / mean);
  std::printf("budget @ 30 FPS  : %6.3f ms/кадр = %4.1f%% кадра (33.3 ms)\n", frame_cost(30), frame_cost(30) / 33.3 * 100);
  std::printf("budget @ 72 FPS  : %6.3f ms/кадр = %4.1f%% кадра (13.9 ms)\n", frame_cost(72), frame_cost(72) / 13.9 * 100);
  std::printf("budget @ 90 FPS  : %6.3f ms/кадр = %4.1f%% кадра (11.1 ms)\n", frame_cost(90), frame_cost(90) / 11.1 * 100);

  std::printf("\nRESULT rtf=%.3f ms_per_step=%.3f load_ms=%.1f steps=%d\n", rtf, mean, t_load, steps);
  std::fflush(stdout);
  return 0;
}
