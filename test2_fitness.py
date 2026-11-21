#test youssef nour/////////////////
from tournament_engine import (
    generate_round_robin,
    generate_circle_baseline,
    generate_random_baseline,
    load_config,
)

from src.fitness import evaluate_schedule


def main():

    # Load tournament data
    config = load_config(
        "data/tournament_12.json"
    )

    # Generate matches
    matches = generate_round_robin(config.teams)

    print("\n===== TOURNAMENT INFO =====")

    print("Teams:", len(config.teams))
    print("Matches:", len(matches))
    print("Venues:", len(config.venues))
    print("Time Slots:", len(config.time_slots))
    print("Days:", config.number_of_days)

    # Circle Baseline
    circle_schedule = generate_circle_baseline(
        matches,
        config.venues,
        config.time_slots,
        config.number_of_days
    )

    circle_result = evaluate_schedule(
        matches,
        circle_schedule,
        config
    )

    print("\n===== CIRCLE BASELINE =====")

    for key, value in circle_result.items():
        print(f"{key}: {value}")

    # Random Baseline
    random_schedule = generate_random_baseline(
        matches,
        config.venues,
        config.time_slots,
        config.number_of_days,
        seed=42     # seed b 42 34an kol mra random ttl3 nfs rakm 34an a3rf akrnha b genatic , mematic Algorithm 
    )

    random_result = evaluate_schedule(
        matches,
        random_schedule,
        config
    )

    print("\n===== RANDOM BASELINE =====")

    for key, value in random_result.items():
        print(f"{key}: {value}")

    # Comparison
    print("\n===== COMPARISON =====")

    print("Circle Fitness:", circle_result["fitness"])
    print("Random Fitness:", random_result["fitness"])


if __name__ == "__main__":
    main()
