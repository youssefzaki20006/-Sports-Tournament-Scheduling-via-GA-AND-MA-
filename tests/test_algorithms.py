
from math import isclose

from src import (
    load_config,
    generate_round_robin,
    validate_schedule,
    validate_conflicts
)

from src.ga import run_ga
from src.ma import run_ma
from src.fitness import evaluate_schedule


TEST_CASES = {
    "Default": {},
    "Roulette": {
        "selection_method": "roulette"
    },
    "Single-Point": {
        "crossover_method": "single_point"
    },
    "Swap": {
        "mutation_method": "swap"
    },
    "Move": {
        "mutation_method": "move"
    },
    "No Elitism": {
        "elite_size": 0
    },
    "Combined": {
        "selection_method": "roulette",
        "crossover_method": "single_point",
        "mutation_method": "swap",
        "elite_size": 0
    }
}


INVALID_PARAMETERS = {
    "Zero Population": {"population_size": 0},
    "Negative Population": {"population_size": -1},
    "Negative Generations": {"generations": -1},
    "Negative Mutation Rate": {"mutation_rate": -0.1},
    "High Mutation Rate": {"mutation_rate": 1.1},
    "Negative Crossover Rate": {"crossover_rate": -0.1},
    "High Crossover Rate": {"crossover_rate": 1.1},
    "Negative Elite Size": {"elite_size": -1},
    "High Elite Size": {"elite_size": 50},
    "Invalid Selection Method": {"selection_method": "invalid"},
    "Invalid Crossover Method": {"crossover_method": "invalid"},
    "Invalid Mutation Method": {"mutation_method": "invalid"}
}


INVALID_MA_PARAMETERS = {
    "Negative Local Search Iterations": {
        "ls_iterations": -1
    },
    "Negative Local Search Individuals": {
        "ls_individuals": -1
    },
    "High Local Search Individuals": {
        "ls_individuals": 51
    }
}


def check_result(result, matches, config, generations):

    schedule = result["best_schedule"]

    assert schedule is not None

    errors = validate_schedule(
        matches,
        schedule,
        config.venues,
        config.time_slots,
        config.number_of_days,
        teams=config.teams
    )

    conflicts = validate_conflicts(matches, schedule)

    metrics = evaluate_schedule(matches, schedule, config)

    history = result["history"]

    assert not errors, errors

    assert len(schedule.get_assignments()) == len(matches)

    assert len(history) == generations + 1

    assert all(
        history[i] <= history[i + 1]
        for i in range(len(history) - 1)
    )

    assert isclose(
        result["best_fitness"],
        metrics["fitness"]
    )

    assert isclose(
        history[-1],
        result["best_fitness"]
    )

    assert metrics["penalty"] >= 0
    assert 0 < metrics["fitness"] <= 1
    assert result["time"] >= 0

    print(f"Validation Errors: {len(errors)}")
    print(f"Conflicts: {len(conflicts)}")

    for key, value in metrics.items():
        print(f"{key}: {value}")

    print(f"Time: {result['time']:.4f}s")
    print("Test Passed!")


def test_invalid_parameters(
    algorithm_name, algorithm, matches, config
):

    cases = INVALID_PARAMETERS.copy()

    if algorithm_name == "MA":
        cases.update(INVALID_MA_PARAMETERS)

    print(f"\n===== {algorithm_name} INPUT VALIDATION =====")

    for case_name, settings in cases.items():

        parameters = {
            "population_size": 50,
            "generations": 100,
            "seed": 42,
            **settings
        }

        try:
            algorithm(matches, config, **parameters)

        except ValueError:
            print(f"{case_name}: Passed")

        else:
            raise AssertionError(
                f"{algorithm_name} accepted invalid input: "
                f"{case_name}"
            )

    print(f"All {algorithm_name} input validation tests passed!")


def main():

    config = load_config("data/tournament_8.json")
    matches = generate_round_robin(config.teams)

    generations = 100

    algorithms = {
        "GA": run_ga,
        "MA": run_ma
    }

    for algorithm_name, algorithm in algorithms.items():

        print(f"\n===== {algorithm_name} TESTS =====")

        for case_name, settings in TEST_CASES.items():

            print(f"\n--- {case_name} ---")

            parameters = {
                "population_size": 50,
                "generations": generations,
                "mutation_rate": 0.1,
                "seed": 42,
                **settings
            }

            if algorithm_name == "MA":
                parameters.update({
                    "ls_iterations": 50,
                    "ls_individuals": 3
                })

            result = algorithm(
                matches,
                config,
                **parameters
            )

            check_result(
                result,
                matches,
                config,
                generations
            )

        print(f"\nAll {algorithm_name} tests passed!")

        test_invalid_parameters(
            algorithm_name,
            algorithm,
            matches,
            config
        )

    print("\nAll algorithm tests passed!")


if __name__ == "__main__":
    main()
