import random
import time

from src.fitness import calculate_fitness
from src.operators import (
    create_population,
    tournament_selection,
    crossover,
    mutate,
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
    seed=None
):
    """Memetic Algorithm = GA + local search on the best individuals."""

    start_time = time.time()

    rng = random.Random(seed)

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

            parent1 = tournament_selection(population, fitnesses, rng)
            parent2 = tournament_selection(population, fitnesses, rng)

            if rng.random() < crossover_rate:
                child = crossover(parent1, parent2, matches, rng)
            else:
                child = parent1.clone()

            child = mutate(child, config, mutation_rate, rng)

            new_population.append(child)

        population = new_population

    return {
        "best_schedule": best_schedule,
        "best_fitness": best_fitness,
        "history": history,
        "time": time.time() - start_time
    }
