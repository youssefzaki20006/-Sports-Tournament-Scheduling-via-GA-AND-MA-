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

    result = run_ga(
        matches,
        config,
        population_size=50,
        generations=100,
        mutation_rate=0.1,
        seed=42
    )

    print("Circle Fitness :", calculate_fitness(matches, circle, config))
    print("Random Fitness :", calculate_fitness(matches, random_schedule, config))
    print("GA Fitness     :", result["best_fitness"])
    print("GA Time (sec)  :", round(result["time"], 2))

    print("First 5 history:", [round(f, 6) for f in result["history"][:5]])
    print("Last 5 history :", [round(f, 6) for f in result["history"][-5:]])

    best = result["best_schedule"]

    errors = validate_schedule(
        matches, best, config.venues, config.time_slots,
        config.number_of_days, teams=config.teams
    )

    conflicts = validate_conflicts(matches, best)

    print("Validation errors:", len(errors))
    print("Conflicts        :", len(conflicts))


if __name__ == "__main__":
    main()