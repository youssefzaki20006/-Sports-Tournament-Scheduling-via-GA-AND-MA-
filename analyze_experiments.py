import json
import csv
import argparse
from pathlib import Path
from statistics import mean, stdev

from experiments import (
    EXPERIMENTS,
    DEFAULT_PARAMS,
    SEEDS
)

ROOT = Path(__file__).resolve().parent
EXPERIMENTS_DIR = ROOT / "results" / "experiments"

ALGORITHMS = ["Random", "Circle", "GA", "MA"]

METRICS = [
    "venue_conflicts",
    "team_conflicts",
    "rest_violations",
    "time_imbalance",
    "penalty",
    "fitness",
    "execution_time"
]


def get_result_path(group, parameter, value, seed):

    params = DEFAULT_PARAMS.copy()
    params[parameter] = value

    if params == DEFAULT_PARAMS:
        folder = f"size_12_seed_{seed}"
    else:
        folder = f"{group}_{value}_seed_{seed}"

    return EXPERIMENTS_DIR / folder / "comparison.json"


def load_results(group, parameter, values):

    raw_results = []

    for value in values:
        for seed in SEEDS:

            file_path = get_result_path(
                group, parameter, value, seed
            )

            with open(file_path, encoding="utf-8") as file:
                data = json.load(file)

            for algorithm in ALGORITHMS:

                result = data["results"][algorithm]

                row = {
                    parameter: value,
                    "seed": seed,
                    "algorithm": algorithm
                }

                for metric in METRICS:
                    row[metric] = result[metric]

                raw_results.append(row)

    return raw_results


def calculate_summary(raw_results, parameter, values):

    summary = []

    for value in values:
        for algorithm in ALGORITHMS:

            group = [
                row for row in raw_results
                if row[parameter] == value
                and row["algorithm"] == algorithm
            ]

            row = {
                parameter: value,
                "algorithm": algorithm,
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

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--experiment",
        choices=list(EXPERIMENTS.keys()),
        default="population"
    )

    args = parser.parse_args()

    group = args.experiment
    parameter, values = EXPERIMENTS[group]

    raw_results = load_results(
        group, parameter, values
    )

    summary = calculate_summary(
        raw_results, parameter, values
    )

    save_csv(
        raw_results,
        EXPERIMENTS_DIR / f"{group}_raw_results.csv"
    )

    save_csv(
        summary,
        EXPERIMENTS_DIR / f"{group}_summary.csv"
    )

    for row in summary:

        print(
            f"{parameter}: {row[parameter]} | "
            f"{row['algorithm']} | "
            f"Penalty: {row['penalty_mean']:.2f} | "
            f"Fitness: {row['fitness_mean']:.8f} | "
            f"Time: {row['execution_time_mean']:.4f}s"
        )

    print("\nAnalysis completed successfully!")


if __name__ == "__main__":
    main()