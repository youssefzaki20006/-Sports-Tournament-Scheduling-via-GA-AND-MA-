import os
import sys

from src import (
    load_config,
    generate_round_robin,
    generate_circle_baseline,
    generate_random_baseline,
)
from src.ga import run_ga
from src.ma import run_ma
from src import visualization as vis

SEED = 42
OUT = os.path.join("results", "schedules")


def main():
    teams = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    config = load_config(os.path.join("data", f"tournament_{teams}.json"))
    matches = generate_round_robin(config.teams)
    os.makedirs(OUT, exist_ok=True)

    ga = run_ga(matches, config, seed=SEED)
    ma = run_ma(matches, config, seed=SEED)

    schedules = {
        "circle": generate_circle_baseline(
            matches, config.venues, config.time_slots, config.number_of_days),
        "random": generate_random_baseline(
            matches, config.venues, config.time_slots, config.number_of_days,
            seed=SEED),
        "ga": ga["best_schedule"],
        "ma": ma["best_schedule"],
    }

    for name, schedule in schedules.items():
        label = name.upper() if name in ("ga", "ma") else name.capitalize()
        base = os.path.join(OUT, f"{name}_{teams}")
        vis.save_schedule_csv(matches, schedule, config, base + "_schedule.csv")
        vis.save_figure(
            vis.plot_calendar(matches, schedule, config,
                              f"{label} schedule ({teams} teams)"),
            base + "_calendar.png")
        vis.save_figure(
            vis.plot_team_view(matches, schedule, config,
                               f"{label} schedule per team ({teams} teams)"),
            base + "_team_view.png")
        print(f"\n{label}\n{vis.violations_text(matches, schedule, config)}")

    histories = {"GA": ga["history"], "MA": ma["history"]}
    vis.save_figure(vis.plot_convergence(histories),
                    os.path.join(OUT, f"ga_vs_ma_convergence_{teams}.png"))
    print(f"\nSaved in {OUT}/")


if __name__ == "__main__":
    main()
