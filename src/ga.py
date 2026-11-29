import random
import time

from src.fitness import calculate_fitness
from src.operators import (
    create_population,
    tournament_selection,
    crossover,
    mutate,
)


def run_ga(
    matches,
    config,
    population_size=50,
    generations=100,
    mutation_rate=0.1,
    crossover_rate=0.8,
    elite_size=2,
    seed=None
):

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

        best_index = max(
            range(len(population)),
            key=lambda i: fitnesses[i]
        )

        if fitnesses[best_index] > best_fitness:
            best_fitness = fitnesses[best_index]
            best_schedule = population[best_index].clone()

        history.append(best_fitness)

        if generation == generations:
            break

        sorted_indexes = sorted(
            range(len(population)),
            key=lambda i: fitnesses[i],
            reverse=True
        )

        new_population = [
            population[i].clone()
            for i in sorted_indexes[:elite_size]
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
