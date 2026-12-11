import csv
from pathlib import Path
from statistics import mean, stdev

from src.data_manager import load_config, save_tournament, save_json
from src.match_generator import generate_round_robin
from src.fitness import evaluate_schedule
from src.ga import run_ga
from src.ma import run_ma

ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "results" / "final_experiments"

TEAM_SIZES = [8, 12, 20]
SEEDS = [7, 99, 2027]

CONFIGURATIONS = {
    "GA_Default": {
        "algorithm": run_ga,
        "params": {
            "population_size": 50,
            "generations": 100,
            "mutation_rate": 0.1,
            "crossover_rate": 0.8
        }
    },

    "GA_Tuned": {
        "algorithm": run_ga,
        "params": {
            "population_size": 100,
            "generations": 200,
            "mutation_rate": 0.2,
            "crossover_rate": 0.8
        }
    },

    "MA_Default": {
        "algorithm": run_ma,
        "params": {
            "population_size": 50,
            "generations": 100,
            "mutation_rate": 0.1,
            "crossover_rate": 0.8,
            "ls_iterations": 50,
            "ls_individuals": 3
        }
    },

    "MA_Tuned": {
        "algorithm": run_ma,
        "params": {
            "population_size": 20,
            "generations": 50,
            "mutation_rate": 0.1,
            "crossover_rate": 0.8,
            "ls_iterations": 10,
            "ls_individuals": 3
        }
    }
}


METRICS = [
    "venue_conflicts",
    "team_conflicts",
    "rest_violations",
    "time_imbalance",
    "penalty",
    "fitness",
    "execution_time"
]


def run_experiment(teams, seed, name, settings):

    config_path = ROOT / "data" / f"tournament_{teams}.json"

    config = load_config(str(config_path))
    matches = generate_round_robin(config.teams)

    output = OUTPUT_DIR / f"{name}_{teams}_seed_{seed}"
    output.mkdir(parents=True, exist_ok=True)

    algorithm = settings["algorithm"]
    params = settings["params"]

    result = algorithm(
        matches,
        config,
        seed=seed,
        **params
    )

    schedule = result["best_schedule"]

    metrics = evaluate_schedule(
        matches, schedule, config
    )

    row = {
        "teams": teams,
        "seed": seed,
        "algorithm": name,
        **metrics,
        "execution_time": result["time"]
    }

    save_tournament(
        config,
        matches,
        schedule,
        str(output / "tournament.json")
    )

    save_json(
        {
            "parameters": params,
            "results": row
        },
        str(output / "comparison.json")
    )

    save_json(
        result["history"],
        str(output / "fitness_history.json")
    )

    return row


def calculate_summary(raw_results):

    summary = []

    for teams in TEAM_SIZES:
        for name in CONFIGURATIONS:

            group = [
                row for row in raw_results
                if row["teams"] == teams
                and row["algorithm"] == name
            ]

            row = {
                "teams": teams,
                "algorithm": name,
                "runs": len(group)
            }

            for metric in METRICS:

                numbers = [
                    item[metric] for item in group
                ]

                row[f"{metric}_mean"] = mean(numbers)

                row[f"{metric}_std"] = (
                    stdev(numbers)
                    if len(numbers) > 1 else 0
                )

            summary.append(row)

    return summary


def save_csv(rows, file_path):

    with open(
        file_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()
        writer.writerows(rows)


def main():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    raw_results = []

    total = (
        len(TEAM_SIZES)
        * len(SEEDS)
        * len(CONFIGURATIONS)
    )

    current = 0

    for teams in TEAM_SIZES:
        for seed in SEEDS:
            for name, settings in CONFIGURATIONS.items():

                current += 1

                print(f"\nExperiment {current}/{total}")
                print(
                    f"Teams: {teams} | "
                    f"Seed: {seed} | "
                    f"Algorithm: {name}",
                    flush=True
                )

                row = run_experiment(
                    teams, seed, name, settings
                )

                raw_results.append(row)

                print(f"Penalty: {row['penalty']:.2f}")
                print(f"Fitness: {row['fitness']:.8f}")
                print(
                    f"Time: {row['execution_time']:.4f}s"
                )

    summary = calculate_summary(raw_results)

    save_csv(
        raw_results,
        OUTPUT_DIR / "final_raw_results.csv"
    )

    save_csv(
        summary,
        OUTPUT_DIR / "final_summary.csv"
    )

    print("\n========== FINAL SUMMARY ==========")

    for row in summary:

        print(
            f"Teams: {row['teams']} | "
            f"{row['algorithm']} | "
            f"Penalty: {row['penalty_mean']:.2f} | "
            f"Fitness: {row['fitness_mean']:.8f} | "
            f"Time: {row['execution_time_mean']:.4f}s"
        )

    print("\nAll final experiments completed!")


if __name__ == "__main__":
    main()