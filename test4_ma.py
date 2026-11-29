from src import (
    generate_round_robin,
    generate_circle_baseline,
    generate_random_baseline,
    validate_schedule,
    validate_conflicts,
    load_config,
)

from src.fitness import calculate_fitness
from src.ga import run_ga
from src.ma import run_ma


def main():

    config = load_config("data/tournament_8.json")

    matches = generate_round_robin(config.teams)

    circle = generate_circle_baseline(
        matches, config.venues, config.time_slots, config.number_of_days
    )

    random_schedule = generate_random_baseline(
        matches, config.venues, config.time_slots,
        config.number_of_days, seed=42
    )

    ga_result = run_ga(
        matches, config,
        population_size=50, generations=100,
        mutation_rate=0.1, seed=42
    )

    ma_result = run_ma(
        matches, config,
        population_size=50, generations=100,
        mutation_rate=0.1, seed=42
    )

    print("Circle Fitness :", calculate_fitness(matches, circle, config))
    print("Random Fitness :", calculate_fitness(matches, random_schedule, config))
    print("GA Fitness     :", ga_result["best_fitness"], "| time:", round(ga_result["time"], 2))
    print("MA Fitness     :", ma_result["best_fitness"], "| time:", round(ma_result["time"], 2))

    best = ma_result["best_schedule"]

    errors = validate_schedule(
        matches, best, config.venues, config.time_slots,
        config.number_of_days, teams=config.teams
    )

    conflicts = validate_conflicts(matches, best)

    print("MA validation errors:", len(errors))
    print("MA conflicts        :", len(conflicts))


if __name__ == "__main__":
    main()