import argparse
from pathlib import Path
from time import perf_counter

from src import (
    generate_round_robin,
    generate_circle_baseline,
    generate_random_baseline,
    validate_schedule,
    validate_conflicts,
    load_config
)

from src.data_manager import save_tournament, save_json
from src.fitness import evaluate_schedule
from src.ga import run_ga
from src.ma import run_ma


ROOT = Path(__file__).resolve().parent.parent


def main():

    
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--config",
        default=str(ROOT / "data/tournament_8.json")
    )

    parser.add_argument("--population", type=int, default=50)
    parser.add_argument("--generations", type=int, default=100)
    parser.add_argument("--mutation", type=float, default=0.1)
    parser.add_argument("--crossover", type=float, default=0.8)
    parser.add_argument(
        "--selection-method",
        choices=["tournament", "roulette"],
        default="tournament"
    )

    parser.add_argument(
        "--crossover-method",
        choices=["uniform", "single_point"],
        default="uniform"
    )

    parser.add_argument(
        "--mutation-method",
        choices=["hybrid", "swap", "move"],
        default="hybrid"
    )

    parser.add_argument(
        "--elite-size",
        type=int,
        default=2
    )
    parser.add_argument("--ls-iterations", type=int, default=50)
    parser.add_argument("--ls-individuals", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--output",
        default=str(ROOT / "results" / "main")
    )

    args = parser.parse_args()
    
    if args.population < 1:
        parser.error("Population must be positive.")

    if not 0 <= args.elite_size < args.population:
      parser.error("Elite size must be between 0 and population - 1.")

    
    config = load_config(args.config)
    matches = generate_round_robin(config.teams)

    print("Teams:", len(config.teams))
    print("Matches:", len(matches))
    print("Days:", config.number_of_days)

    
    start = perf_counter()

    circle = generate_circle_baseline(
        matches,
        config.venues,
        config.time_slots,
        config.number_of_days
    )

    circle_time = perf_counter() - start

    
    start = perf_counter()

    random_schedule = generate_random_baseline(
        matches,
        config.venues,
        config.time_slots,
        config.number_of_days,
        seed=args.seed
    )

    random_time = perf_counter() - start

    
    parameters = {
    "population_size": args.population,
    "generations": args.generations,
    "mutation_rate": args.mutation,
    "crossover_rate": args.crossover,
    "seed": args.seed,
    "selection_method": args.selection_method,
    "crossover_method": args.crossover_method,
    "mutation_method": args.mutation_method,
    "elite_size": args.elite_size
    }

    
    ga_result = run_ga(
        matches,
        config,
        **parameters
    )

    
    ma_result = run_ma(
        matches,
        config,
        **parameters,
        ls_iterations=args.ls_iterations,
        ls_individuals=args.ls_individuals
    )

    
    results = {
        "Circle": (circle, circle_time),
        "Random": (random_schedule, random_time),
        "GA": (
            ga_result["best_schedule"],
            ga_result["time"]
        ),
        "MA": (
            ma_result["best_schedule"],
            ma_result["time"]
        )
    }

    
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    comparison = {}

    
    for name, (schedule, elapsed) in results.items():

        metrics = evaluate_schedule(
            matches, schedule, config
        )

        errors = validate_schedule(
            matches,
            schedule,
            config.venues,
            config.time_slots,
            config.number_of_days,
            teams=config.teams
        )

        conflicts = validate_conflicts(
            matches, schedule
        )

        comparison[name] = {
            **metrics,
            "execution_time": elapsed,
            "validation_errors": errors,
            "conflicts": conflicts
        }

        print(f"\n--- {name} ---")

        for key, value in metrics.items():
            print(f"{key}: {value}")

        print("Validation Errors:", len(errors))
        print("Conflict Groups:", len(conflicts))
        print(f"Execution Time: {elapsed:.4f}s")

        
        save_tournament(
            config,
            matches,
            schedule,
            str(output_dir / f"{name.lower()}_tournament.json")
        )

    
    save_json(
        {
            "parameters": vars(args),
            "results": comparison
        },
        output_dir / "comparison.json"
    )

    
    save_json(
        {
            "GA": ga_result["history"],
            "MA": ma_result["history"]
        },
        output_dir / "fitness_history.json"
    )

    print("\nAll results saved successfully!")


if __name__ == "__main__":
    main()