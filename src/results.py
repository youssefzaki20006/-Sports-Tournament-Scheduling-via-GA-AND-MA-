"""
results.py

Reads the CSV files made by experiments.py and creates:
- results/summary.csv      average results per method and tournament
- results/plots/*.png      graphs for the report

Run from the project root, AFTER experiments.py:
    python -m src.results
"""

import csv
import os
import statistics
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")  # save images to files, no windows
import matplotlib.pyplot as plt


RESULTS_DIR = "results"
PLOTS_DIR = os.path.join(RESULTS_DIR, "plots")

METHOD_LABELS = {
    "circle_baseline": "Circle baseline",
    "random_baseline": "Random baseline",
    "ga": "GA",
    "ma": "MA",
}


def read_csv(filename):
    path = os.path.join(RESULTS_DIR, filename)
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def mean(values):
    return sum(values) / len(values)


def stdev(values):
    return statistics.stdev(values) if len(values) > 1 else 0.0


def group(rows, *keys):
    """Groups rows by the given column names. Returns {(value1, value2...): [rows]}."""
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in keys)].append(row)
    return groups


def make_summary(rows):
    """Average and spread (standard deviation) per tournament and method."""
    summary = []

    for (tournament, method), items in group(rows, "tournament", "method").items():
        penalties = [float(r["penalty"]) for r in items]
        fitnesses = [float(r["fitness"]) for r in items]
        times = [float(r["time"]) for r in items]

        summary.append({
            "tournament": tournament,
            "method": method,
            "runs": len(items),
            "mean_penalty": mean(penalties),
            "std_penalty": stdev(penalties),
            "mean_fitness": mean(fitnesses),
            "mean_time": mean(times),
        })

    os.makedirs(RESULTS_DIR, exist_ok=True)
    path = os.path.join(RESULTS_DIR, "summary.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        writer.writeheader()
        writer.writerows(summary)

    print(f"Saved {path}\n")
    print(f"{'tournament':<18}{'method':<18}{'penalty':>10}{'std':>8}{'fitness':>12}{'time(s)':>10}")
    for s in summary:
        print(
            f"{s['tournament']:<18}{s['method']:<18}"
            f"{s['mean_penalty']:>10.1f}{s['std_penalty']:>8.1f}"
            f"{s['mean_fitness']:>12.6f}{s['mean_time']:>10.3f}"
        )

    return summary


def find(summary, tournament, method):
    for row in summary:
        if row["tournament"] == tournament and row["method"] == method:
            return row
    return None


def tournament_label(name):
    """tournament_12 -> '12 teams'"""
    return name.split("_")[-1] + " teams"


def save(fig, filename):
    path = os.path.join(PLOTS_DIR, filename)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"Saved {path}")


def plot_penalty_bars(summary):
    """Average penalty per method, for each tournament. Lower is better."""
    tournaments = list(dict.fromkeys(s["tournament"] for s in summary))
    methods = ["circle_baseline", "random_baseline", "ga", "ma"]
    width = 0.2

    fig, ax = plt.subplots(figsize=(10, 5))

    for i, method in enumerate(methods):
        values = []
        errors = []
        for t in tournaments:
            row = find(summary, t, method)
            values.append(row["mean_penalty"])
            errors.append(row["std_penalty"])

        positions = [j + (i - 1.5) * width for j in range(len(tournaments))]
        ax.bar(positions, values, width, yerr=errors, capsize=3,
               label=METHOD_LABELS[method])

    ax.set_xticks(range(len(tournaments)))
    ax.set_xticklabels([tournament_label(t) for t in tournaments])
    ax.set_ylabel("Penalty (lower is better)")
    ax.set_title("Solution quality: average penalty over 5 seeds")
    ax.legend()
    save(fig, "penalty_comparison.png")


def plot_time_bars(summary):
    """Average run time for GA and MA. Baselines are skipped because they are almost instant."""
    tournaments = list(dict.fromkeys(s["tournament"] for s in summary))
    methods = ["ga", "ma"]
    width = 0.35

    fig, ax = plt.subplots(figsize=(9, 5))

    for i, method in enumerate(methods):
        values = [find(summary, t, method)["mean_time"] for t in tournaments]
        positions = [j + (i - 0.5) * width for j in range(len(tournaments))]
        ax.bar(positions, values, width, label=METHOD_LABELS[method])

    ax.set_xticks(range(len(tournaments)))
    ax.set_xticklabels([tournament_label(t) for t in tournaments])
    ax.set_ylabel("Average execution time (seconds)")
    ax.set_title("Execution time: GA vs MA")
    ax.legend()
    save(fig, "time_comparison.png")


def plot_convergence(history):
    """
    One separate figure per tournament and method (GA and MA).
    Thin lines are single seeds, the thick line is the average.
    """
    for (tournament,), items in group(history, "tournament").items():
        for method in ["ga", "ma"]:
            method_rows = [r for r in items if r["method"] == method]

            fig, ax = plt.subplots(figsize=(8, 5))

            for (seed,), run_rows in group(method_rows, "seed").items():
                run_rows.sort(key=lambda r: int(r["generation"]))
                gens = [int(r["generation"]) for r in run_rows]
                best = [float(r["best_fitness"]) for r in run_rows]
                ax.plot(gens, best, linewidth=1, alpha=0.4)

            per_gen = group(method_rows, "generation")
            gens_sorted = sorted(per_gen.keys(), key=lambda g: int(g[0]))
            avg = [mean([float(r["best_fitness"]) for r in per_gen[g]]) for g in gens_sorted]
            ax.plot([int(g[0]) for g in gens_sorted], avg,
                    color="black", linewidth=2.5, label="average of seeds")

            ax.set_title(f"{METHOD_LABELS[method]} progress on {tournament_label(tournament)}")
            ax.set_xlabel("Generation")
            ax.set_ylabel("Best fitness so far (higher is better)")
            ax.legend()

            save(fig, f"convergence_{method}_{tournament}.png")


def plot_sweeps(sweep_rows):
    """One figure per setting: penalty of GA and MA as that setting changes."""
    for (parameter,), items in group(sweep_rows, "parameter").items():
        fig, ax = plt.subplots(figsize=(7, 5))

        for method in ["ga", "ma"]:
            method_rows = [r for r in items if r["method"] == method]
            values = sorted(set(float(r["value"]) for r in method_rows))

            means = []
            errors = []
            for v in values:
                penalties = [float(r["penalty"]) for r in method_rows if float(r["value"]) == v]
                means.append(mean(penalties))
                errors.append(stdev(penalties))

            ax.errorbar(values, means, yerr=errors, marker="o", capsize=4,
                        label=METHOD_LABELS[method])

        ax.set_xlabel(parameter.replace("_", " "))
        ax.set_ylabel("Penalty (lower is better)")
        ax.set_title(f"Effect of {parameter.replace('_', ' ')} (12 teams)")
        ax.legend()
        save(fig, f"sweep_{parameter}.png")


def main():
    os.makedirs(PLOTS_DIR, exist_ok=True)

    comparison = read_csv("comparison.csv")
    history = read_csv("history.csv")

    summary = make_summary(comparison)

    plot_penalty_bars(summary)
    plot_time_bars(summary)
    plot_convergence(history)

    if os.path.exists(os.path.join(RESULTS_DIR, "sweep.csv")):
        plot_sweeps(read_csv("sweep.csv"))
    else:
        print("sweep.csv not found; skipping sweep plots. Run experiments.py sweep first.")


if __name__ == "__main__":
    main()
