import csv
import json
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent

RESULTS_DIR = ROOT / "results"
EXPERIMENTS_DIR = RESULTS_DIR / "experiments"
FINAL_DIR = RESULTS_DIR / "final_experiments"
PLOTS_DIR = RESULTS_DIR / "plots"

METHOD_LABELS = {
    "Circle": "Circle Baseline",
    "Random": "Random Baseline",
    "GA": "GA",
    "MA": "MA"
}

COLORS = {
    "Circle": "#64748b",
    "Random": "#ef4444",
    "GA": "#2563eb",
    "MA": "#16a34a"
}

SEEDS = [42, 123, 2026]
TEAM_SIZES = [8, 12, 20]

def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)
    

def find(summary, parameter, value, algorithm):
    for row in summary:
        if (
            row[parameter] == str(value)
            and row["algorithm"] == algorithm
        ):
            return row

    raise ValueError(
        f"Missing result: {parameter}={value}, "
        f"algorithm={algorithm}"
    )


def save(fig, filename):
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)

    path = PLOTS_DIR / filename

    fig.tight_layout()
    fig.savefig(path, dpi=300)
    plt.close(fig)

    print(f"Saved {path}")

def plot_penalty_bars(summary):
    teams = sorted({
        int(row["teams"]) for row in summary
    })

    methods = ["Circle", "Random", "GA", "MA"]
    width = 0.2

    fig, ax = plt.subplots(figsize=(10, 5))

    for i, method in enumerate(methods):
        rows = [
            find(summary, "teams", t, method)
            for t in teams
        ]

        values = [
            float(row["penalty_mean"])
            for row in rows
        ]

        errors = [
            float(row["penalty_std"])
            for row in rows
        ]

        positions = [
            j + (i - 1.5) * width
            for j in range(len(teams))
        ]

        ax.bar(
            positions,
            values,
            width,
            yerr=errors,
            capsize=4,
            label=METHOD_LABELS[method],
            color=COLORS[method]
        )

    ax.set_xticks(range(len(teams)))
    ax.set_xticklabels([f"{t} teams" for t in teams])

    ax.set_ylabel("Mean penalty (lower is better)")
    ax.set_title("Solution Quality Comparison (3 Seeds)")

    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)
    ax.legend()

    save(fig, "penalty_comparison.png")

def plot_time_bars(summary):
    teams = sorted({
        int(row["teams"]) for row in summary
    })

    methods = ["GA", "MA"]
    width = 0.35

    fig, ax = plt.subplots(figsize=(9, 5))

    for i, method in enumerate(methods):
        rows = [
            find(summary, "teams", t, method)
            for t in teams
        ]

        values = [
            float(row["execution_time_mean"])
            for row in rows
        ]

        errors = [
            float(row["execution_time_std"])
            for row in rows
        ]

        positions = [
            j + (i - 0.5) * width
            for j in range(len(teams))
        ]

        ax.bar(
            positions,
            values,
            width,
            yerr=errors,
            capsize=4,
            label=METHOD_LABELS[method],
            color=COLORS[method]
        )

    ax.set_xticks(range(len(teams)))
    ax.set_xticklabels([f"{t} teams" for t in teams])

    ax.set_ylabel("Mean execution time (seconds)")
    ax.set_title("Execution Time: GA vs MA (3 Seeds)")

    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)
    ax.legend()

    save(fig, "time_comparison.png")

def plot_convergence():

    for teams in TEAM_SIZES:

        for method in ["GA", "MA"]:

            fig, ax = plt.subplots(figsize=(9, 5))

            histories = []

            for seed in SEEDS:

                path = (
                    EXPERIMENTS_DIR
                    / f"size_{teams}_seed_{seed}"
                    / "fitness_history.json"
                )

                history = read_json(path)[method]
                histories.append(history)

                generations = range(len(history))

                ax.plot(
                    generations,
                    history,
                    linewidth=1,
                    alpha=0.4,
                    label=f"Seed {seed}"
                )

            average_history = [
                mean(values)
                for values in zip(*histories)
            ]

            ax.plot(
                range(len(average_history)),
                average_history,
                color=COLORS[method],
                linewidth=2.5,
                label="Mean fitness"
            )

            ax.set_title(
                f"{method} Convergence ({teams} Teams)"
            )

            ax.set_xlabel("Generation")
            ax.set_ylabel("Best fitness so far")

            ax.grid(alpha=0.2)
            ax.legend()

            save(
                fig,
                f"convergence_{method.lower()}_{teams}.png"
            )

def plot_sweeps():

    experiments = {
        "population": ("population", "Population Size"),
        "generations": ("generations", "Number of Generations"),
        "mutation": ("mutation", "Mutation Rate"),
        "local_search": ("ls_iterations", "Local Search Iterations"),
        "selection_method": ("selection_method", "Parent Selection"),
        "crossover_method": ("crossover_method", "Crossover Method"),
        "mutation_method": ("mutation_method", "Mutation Method"),
        "elite_size": ("elite_size", "Elite Size")
    }

    for experiment, (parameter, title) in experiments.items():

        summary = read_csv(
            EXPERIMENTS_DIR / f"{experiment}_summary.csv"
        )

        values = list(dict.fromkeys(
            row[parameter] for row in summary
        ))

        fig, ax = plt.subplots(figsize=(9, 5))

        width = 0.35

        for i, method in enumerate(["GA", "MA"]):

            rows = [
                find(summary, parameter, value, method)
                for value in values
            ]

            penalties = [
                float(row["penalty_mean"])
                for row in rows
            ]

            errors = [
                float(row["penalty_std"])
                for row in rows
            ]

            positions = [
                j + (i - 0.5) * width
                for j in range(len(values))
            ]

            ax.bar(
                positions,
                penalties,
                width,
                yerr=errors,
                capsize=4,
                label=METHOD_LABELS[method],
                color=COLORS[method]
            )

        ax.set_xticks(range(len(values)))
        ax.set_xticklabels([
            value.replace("_", " ").title()
            for value in values
        ])

        ax.set_xlabel(title)
        ax.set_ylabel("Mean penalty (lower is better)")
        ax.set_title(f"Effect of {title} (12 Teams, 3 Seeds)")

        ax.grid(axis="y", alpha=0.2)
        ax.set_axisbelow(True)
        ax.legend()

        save(fig, f"sweep_{experiment}.png")
        
        
def plot_final_comparison():

    summary = read_csv(
        FINAL_DIR / "final_summary.csv"
    )

    teams = sorted({
        int(row["teams"]) for row in summary
    })

    methods = [
        "GA_Default",
        "GA_Tuned",
        "MA_Default",
        "MA_Tuned"
    ]

    colors = {
        "GA_Default": "#93c5fd",
        "GA_Tuned": "#2563eb",
        "MA_Default": "#86efac",
        "MA_Tuned": "#16a34a"
    }

    metrics = [
        (
            "penalty",
            "Mean penalty (lower is better)",
            "Solution Quality: Default vs Tuned"
        ),
        (
            "execution_time",
            "Mean execution time (seconds)",
            "Execution Time: Default vs Tuned"
        )
    ]

    for metric, ylabel, title in metrics:

        fig, ax = plt.subplots(figsize=(10, 5))

        width = 0.2

        for i, method in enumerate(methods):

            rows = [
                find(summary, "teams", t, method)
                for t in teams
            ]

            values = [
                float(row[f"{metric}_mean"])
                for row in rows
            ]

            errors = [
                float(row[f"{metric}_std"])
                for row in rows
            ]

            positions = [
                j + (i - 1.5) * width
                for j in range(len(teams))
            ]

            ax.bar(
                positions,
                values,
                width,
                yerr=errors,
                capsize=4,
                label=method.replace("_", " "),
                color=colors[method]
            )

        ax.set_xticks(range(len(teams)))

        ax.set_xticklabels([
            f"{t} teams" for t in teams
        ])

        ax.set_ylabel(ylabel)
        ax.set_title(title + " (3 Fresh Seeds)")

        ax.grid(axis="y", alpha=0.2)
        ax.set_axisbelow(True)
        ax.legend()

        save(fig, f"final_{metric}_comparison.png")
        
        
def main():
    summary = read_csv(
        EXPERIMENTS_DIR / "size_summary.csv"
    )

    plot_penalty_bars(summary)
    plot_time_bars(summary)
    plot_convergence()
    plot_sweeps()
    plot_final_comparison()

    print("\nAll plots saved successfully!")


if __name__ == "__main__":
    main()