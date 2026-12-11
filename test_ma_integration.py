from src import load_config, generate_round_robin
from src.ma import run_ma
from src.fitness import evaluate_schedule

config = load_config("data/tournament_8.json")
matches = generate_round_robin(config.teams)

test_cases = {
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

for name, settings in test_cases.items():

    result = run_ma(
        matches,
        config,
        population_size=50,
        generations=100,
        ls_iterations=50,
        ls_individuals=3,
        seed=42,
        **settings
    )

    schedule = result["best_schedule"]

    assert schedule is not None

    metrics = evaluate_schedule(matches, schedule, config)

    assert len(schedule.get_assignments()) == len(matches)
    assert len(result["history"]) == 101

    print(f"\n{name}")
    print(f"Penalty: {metrics['penalty']}")
    print(f"Fitness: {result['best_fitness']:.8f}")
    print(f"Time: {result['time']:.4f}s")
    print("Test passed!")

print("\nAll MA integration tests passed!")