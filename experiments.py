import subprocess
import sys
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEEDS = [42, 123, 2026]

DEFAULT_PARAMS = {
    "teams": 12,
    "population": 50,
    "generations": 100,
    "mutation": 0.1,
    "crossover": 0.8,
    "ls_iterations": 50,
    "ls_individuals": 3,
    "selection_method": "tournament",
    "crossover_method": "uniform",
    "mutation_method": "hybrid",
    "elite_size": 2
}

EXPERIMENTS = {
    "size": ("teams", [8, 12, 20]),
    "population": ("population", [20, 50, 100]),
    "generations": ("generations", [50, 100, 200]),
    "mutation": ("mutation", [0.05, 0.1, 0.2]),
    "local_search": ("ls_iterations", [10, 50, 100]),

    "selection_method": (
        "selection_method", ["tournament", "roulette"]
    ),

    "crossover_method": (
        "crossover_method", ["uniform", "single_point"]
    ),

    "mutation_method": (
        "mutation_method", ["hybrid", "swap", "move"]
    ),

    "elite_size": ("elite_size", [0, 2, 5])
}


def run_experiment(group, value, seed, params):

    config = (
        ROOT / "data"
        / f"tournament_{params['teams']}.json"
    )

    output = (
        ROOT / "results" / "experiments"
        / f"{group}_{value}_seed_{seed}"
    )

    # Reuse the default experiment
    if params == DEFAULT_PARAMS:
        output = (
            ROOT / "results" / "experiments"
            / f"size_12_seed_{seed}"
        )

    if (
        (output / "comparison.json").exists()
        and (output / "fitness_history.json").exists()
    ):
        print(f"Skipping existing experiment: {output.name}")
        return

    command = [
        sys.executable,
        "-m", "src.main",
        "--config", str(config),
        "--population", str(params["population"]),
        "--generations", str(params["generations"]),
        "--mutation", str(params["mutation"]),
        "--crossover", str(params["crossover"]),
        "--ls-iterations", str(params["ls_iterations"]),
        "--ls-individuals", str(params["ls_individuals"]),
        "--selection-method", params["selection_method"],
        "--crossover-method", params["crossover_method"],
        "--mutation-method", params["mutation_method"],
        "--elite-size", str(params["elite_size"]),
        "--seed", str(seed),
        "--output", str(output)
    ]

    subprocess.run(command, cwd=ROOT, check=True)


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

    total = len(values) * len(SEEDS)
    current = 0

    for value in values:
        for seed in SEEDS:

            current += 1

            params = DEFAULT_PARAMS.copy()
            params[parameter] = value

            print(f"\nExperiment {current}/{total}")
            print(
                f"{parameter}: {value} | Seed: {seed}",
                flush=True
            )

            run_experiment(
                group, value, seed, params
            )

    print("\nAll experiments completed!")


if __name__ == "__main__":
    main()