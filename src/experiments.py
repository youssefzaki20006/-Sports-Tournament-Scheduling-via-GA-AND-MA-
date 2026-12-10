"""
experiments.py

Runs the experiments for the report and saves the results as CSV files
in the results/ folder. Use results.py afterwards to make the graphs.

Part 1, COMPARISON: circle baseline, random baseline, GA and MA
            on three tournaments (8, 12 and 20 teams), 5 seeds each.
Part 2, SWEEP: changes ONE GA/MA setting at a time (population size,
            mutation rate, elitism) on the 12-team tournament.

Run from the project root:
    python -m src.experiments              # both parts
    python -m src.experiments comparison   # only part 1
    python -m src.experiments sweep        # only part 2
"""

import csv
import os
import sys
import time

from src import (
    load_config,
    generate_round_robin,
    generate_circle_baseline,
    generate_random_baseline,
)
from src.fitness import evaluate_schedule
from src.ga import run_ga
from src.ma import run_ma


# ---------- SETTINGS (change these here, not in the logic below) ----------
RESULTS_DIR = "results"

TOURNAMENTS = [
    "data/tournament_8.json",
    "data/tournament_12.json",
    "data/tournament_20.json",
]
SWEEP_TOURNAMENT = "data/tournament_12.json"
SEEDS = [1, 2, 3, 4, 5]

# Default GA/MA settings, used everywhere except where a sweep changes one value.
DEFAULT_SETTINGS = {
    "population_size": 50,
    "generations": 100,
    "mutation_rate": 0.1,
    "elite_size": 2,
}

SWEEP_VALUES = {
    "population_size": [20, 50, 100],
    "mutation_rate": [0.05, 0.1, 0.2],
    "elite_size": [0, 2, 5],
}


def run_method(method, config, matches, seed, settings):
    """
    Runs one method once and returns its penalty, fitness, time,
    and history (best fitness after each generation; empty for baselines).
    """
    history = []

    if method == "circle_baseline":
        start = time.perf_counter()
        schedule = generate_circle_baseline(
            matches, config.venues, config.time_slots, config.number_of_days
        )
        elapsed = time.perf_counter() - start

    elif method == "random_baseline":
        start = time.perf_counter()
        schedule = generate_random_baseline(
            matches, config.venues, config.time_slots,
            config.number_of_days, seed=seed
        )
        elapsed = time.perf_counter() - start

    elif method == "ga":
        # run_ga does its own timing
        result = run_ga(matches, config, seed=seed, **settings)
        schedule = result["best_schedule"]
        elapsed = result["time"]
        history = result["history"]

    elif method == "ma":
        # run_ma does its own timing
        result = run_ma(matches, config, seed=seed, **settings)
        schedule = result["best_schedule"]
        elapsed = result["time"]
        history = result["history"]

    else:
        raise ValueError(f"Unknown method: {method}")

    scored = evaluate_schedule(matches, schedule, config)

    return {
        "penalty": scored["penalty"],
        "fitness": scored["fitness"],
        "time": elapsed,
        "history": history,
    }


def write_csv(filename, rows):
    """Saves a list of dictionaries as a CSV file in the results folder."""
    if not rows:
        return

    os.makedirs(RESULTS_DIR, exist_ok=True)
    path = os.path.join(RESULTS_DIR, filename)

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {path} ({len(rows)} rows)")


def run_comparison():
    """Part 1: every method on every tournament, with every seed."""
    print("\n=== PART 1: COMPARISON ===")

    methods = ["circle_baseline", "random_baseline", "ga", "ma"]
    summary_rows = []
    history_rows = []

    for path in TOURNAMENTS:
        config = load_config(path)
        matches = generate_round_robin(config.teams)
        tournament = os.path.basename(path).replace(".json", "")

        for method in methods:
            for seed in SEEDS:
                r = run_method(method, config, matches, seed, DEFAULT_SETTINGS)

                summary_rows.append({
                    "tournament": tournament,
                    "teams": len(config.teams),
                    "matches": len(matches),
                    "method": method,
                    "seed": seed,
                    "penalty": r["penalty"],
                    "fitness": r["fitness"],
                    "time": r["time"],
                })

                for generation, best in enumerate(r["history"]):
                    history_rows.append({
                        "tournament": tournament,
                        "method": method,
                        "seed": seed,
                        "generation": generation,
                        "best_fitness": best,
                    })

                print(
                    f"{tournament:<16} {method:<16} seed={seed} "
                    f"penalty={r['penalty']:.1f} time={r['time']:.2f}s",
                    flush=True,
                )

    write_csv("comparison.csv", summary_rows)
    write_csv("history.csv", history_rows)


def run_sweeps():
    """Part 2: change one GA/MA setting at a time on the 12-team tournament."""
    print("\n=== PART 2: SETTING SWEEPS ===")

    config = load_config(SWEEP_TOURNAMENT)
    matches = generate_round_robin(config.teams)
    rows = []

    for parameter, values in SWEEP_VALUES.items():
        for value in values:

            settings = dict(DEFAULT_SETTINGS)
            settings[parameter] = value

            for method in ["ga", "ma"]:
                for seed in SEEDS:
                    r = run_method(method, config, matches, seed, settings)

                    rows.append({
                        "parameter": parameter,
                        "value": value,
                        "method": method,
                        "seed": seed,
                        "penalty": r["penalty"],
                        "fitness": r["fitness"],
                        "time": r["time"],
                    })

                    print(
                        f"{parameter}={value:<5} {method:<3} seed={seed} "
                        f"penalty={r['penalty']:.1f} time={r['time']:.2f}s",
                        flush=True,
                    )

    write_csv("sweep.csv", rows)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"

    if mode in ("all", "comparison"):
        run_comparison()

    if mode in ("all", "sweep"):
        run_sweeps()

    print("\nDone. Next step: python -m src.results")


if __name__ == "__main__":
    main()
