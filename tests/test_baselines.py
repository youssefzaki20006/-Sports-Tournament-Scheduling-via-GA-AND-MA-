from src import (
    generate_round_robin,
    generate_circle_baseline,
    generate_random_baseline,
    validate_schedule,
    validate_conflicts,
    load_config
)

from src.fitness import evaluate_schedule


def test_baseline(name, schedule, matches, config):

    errors = validate_schedule(
        matches,
        schedule,
        config.venues,
        config.time_slots,
        config.number_of_days,
        teams=config.teams
    )

    conflicts = validate_conflicts(matches, schedule)

    metrics = evaluate_schedule(
        matches,
        schedule,
        config
    )

    print(f"\n===== {name} =====")

    print("Validation Errors:", len(errors))
    print("Conflicts:", len(conflicts))

    for key, value in metrics.items():
        print(f"{key}: {value}")

    assert not errors, errors

    assert len(schedule.get_assignments()) == len(matches)

    assert metrics["venue_conflicts"] == 0

    assert metrics["penalty"] >= 0

    assert 0 < metrics["fitness"] <= 1

    if name == "Circle Baseline":
        assert metrics["team_conflicts"] == 0
        assert not conflicts, conflicts

    print("Test Passed!")

    return metrics


def main():

    for num_teams in [8, 12, 20]:

        config = load_config(
            f"data/tournament_{num_teams}.json"
        )

        matches = generate_round_robin(config.teams)

        print(f"\n===== {num_teams} TEAMS =====")
        print("Matches:", len(matches))

        circle = generate_circle_baseline(
            matches,
            config.venues,
            config.time_slots,
            config.number_of_days
        )

        random_schedule = generate_random_baseline(
            matches,
            config.venues,
            config.time_slots,
            config.number_of_days,
            seed=42
        )

        circle_result = test_baseline(
            "Circle Baseline",
            circle,
            matches,
            config
        )

        random_result = test_baseline(
            "Random Baseline",
            random_schedule,
            matches,
            config
        )

        print("\n===== COMPARISON =====")
        print("Circle Penalty:", circle_result["penalty"])
        print("Random Penalty:", random_result["penalty"])

    print("\nAll baseline tests passed!")


if __name__ == "__main__":
    main()