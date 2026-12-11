import random
import time

from src.fitness import calculate_fitness
from src.operators import (
    create_population,
    tournament_selection,
    roulette_wheel_selection,
    crossover,
    single_point_crossover,
    mutate,
    swap_mutation,
    move_mutation,
)
from src.local_search import hill_climbing


def _rank(fitnesses):
    """Return the indexes of the individuals, best first."""

    return sorted(
        range(len(fitnesses)),
        key=lambda i: fitnesses[i],
        reverse=True
    )


def run_ma(
    matches,
    config,
    population_size=50,
    generations=100,
    mutation_rate=0.1,
    crossover_rate=0.8,
    elite_size=2,
    ls_iterations=50,
    ls_individuals=3,
    seed=None,
    selection_method="tournament",
    crossover_method="uniform",
    mutation_method="hybrid"
):
    """Memetic Algorithm = GA + local search on the best individuals."""

    if population_size < 1:
        raise ValueError("Population size must be positive")

    if generations < 0:
        raise ValueError("Generations cannot be negative")

    if not 0 <= mutation_rate <= 1:
        raise ValueError("Mutation rate must be between 0 and 1")

    if not 0 <= crossover_rate <= 1:
        raise ValueError("Crossover rate must be between 0 and 1")

    if not 0 <= elite_size < population_size:
        raise ValueError("Invalid elite size")

    if ls_iterations < 0:
        raise ValueError("Local search iterations cannot be negative")

    if not 0 <= ls_individuals <= population_size:
        raise ValueError("Invalid number of local search individuals")
    
    start_time = time.time()

    rng = random.Random(seed)

    selection_methods = {
        "tournament": tournament_selection,
        "roulette": roulette_wheel_selection
    }

    crossover_methods = {
        "uniform": crossover,
        "single_point": single_point_crossover
    }

    mutation_methods = {
        "hybrid": mutate,
        "swap": swap_mutation,
        "move": move_mutation
    }

    if selection_method not in selection_methods:
        raise ValueError("Invalid selection method")

    if crossover_method not in crossover_methods:
        raise ValueError("Invalid crossover method")

    if mutation_method not in mutation_methods:
        raise ValueError("Invalid mutation method")
    
    select_parent = selection_methods[selection_method]
    apply_crossover = crossover_methods[crossover_method]
    apply_mutation = mutation_methods[mutation_method]


    population = create_population(
        matches, config, population_size, rng
    )

    best_schedule = None
    best_fitness = -1
    history = []

    for generation in range(generations + 1):

        fitnesses = [
            calculate_fitness(matches, schedule, config)
            for schedule in population
        ]

        for i in _rank(fitnesses)[:ls_individuals]:
            population[i], fitnesses[i] = hill_climbing(
                population[i], matches, config, rng, ls_iterations
            )

        ranked = _rank(fitnesses)

        if fitnesses[ranked[0]] > best_fitness:
            best_fitness = fitnesses[ranked[0]]
            best_schedule = population[ranked[0]].clone()

        history.append(best_fitness)

        if generation == generations:
            break

        new_population = [
            population[i].clone()
            for i in ranked[:elite_size]
        ]

        while len(new_population) < population_size:

            parent1 = select_parent(population, fitnesses, rng)
            parent2 = select_parent(population, fitnesses, rng)

            if rng.random() < crossover_rate:
                child = apply_crossover(parent1, parent2, matches, rng)
            else:
                child = parent1.clone()

            child = apply_mutation(child, config, mutation_rate, rng)

            new_population.append(child)

        population = new_population

    return {
        "best_schedule": best_schedule,
        "best_fitness": best_fitness,
        "history": history,
        "time": time.time() - start_time
    }
