from src import (
    Schedule,
    ScheduleAssignment,
    generate_circle_baseline,
    generate_random_baseline,
)


def create_population(matches, config, population_size, rng):

    population = []
    population.append(
        generate_circle_baseline(
            matches,
            config.venues,
            config.time_slots,
            config.number_of_days
        )
    )

    while len(population) < population_size:
        seed = rng.randint(0, 10**9)

        population.append(
            generate_random_baseline(
                matches,
                config.venues,
                config.time_slots,
                config.number_of_days,
                seed=seed
            )
        )

    return population


def tournament_selection(population, fitnesses, rng, tournament_size=3):

    size = min(tournament_size, len(population))

    candidates = rng.sample(range(len(population)), size)

    winner = max(candidates, key=lambda i: fitnesses[i])

    return population[winner]


def roulette_wheel_selection(population, fitnesses, rng):
    """Select a parent with probability proportional to fitness."""

    return rng.choices(
        population,
        weights=fitnesses,
        k=1
    )[0]


def crossover(parent1, parent2, matches, rng):

    child = Schedule()

    for match in matches:

        parent = parent1 if rng.random() < 0.5 else parent2

        a = parent.get_assignment(match.match_id)

        child.add_assignment(
            ScheduleAssignment(
                match_id=a.match_id,
                day=a.day,
                time_slot_id=a.time_slot_id,
                venue_id=a.venue_id
            )
        )

    return child


def single_point_crossover(parent1, parent2, matches, rng):

    if len(matches) < 2:
        return parent1.clone()

    point = rng.randint(1, len(matches) - 1)

    child = Schedule()

    for i, match in enumerate(matches):

        parent = parent1 if i < point else parent2

        a = parent.get_assignment(match.match_id)

        child.add_assignment(
            ScheduleAssignment(
                match_id=a.match_id,
                day=a.day,
                time_slot_id=a.time_slot_id,
                venue_id=a.venue_id
            )
        )

    return child


def mutate(schedule, config, mutation_rate, rng):

    mutant = schedule.clone()

    if rng.random() >= mutation_rate:
        return mutant

    assignments = mutant.get_assignments()

    if not assignments:
        return mutant

    if rng.random() < 0.5 and len(assignments) >= 2:
        a, b = rng.sample(assignments, 2)

        a_cell = (a.day, a.time_slot_id, a.venue_id)
        b_cell = (b.day, b.time_slot_id, b.venue_id)

        mutant.move_assignment(a.match_id, *b_cell)
        mutant.move_assignment(b.match_id, *a_cell)

    else:
        a = rng.choice(assignments)

        mutant.move_assignment(
            a.match_id,
            rng.randint(1, config.number_of_days),
            rng.choice(config.time_slots).slot_id,
            rng.choice(config.venues).venue_id
        )

    return mutant


def swap_mutation(schedule, config, mutation_rate, rng):

    mutant = schedule.clone()

    if rng.random() >= mutation_rate:
        return mutant

    assignments = mutant.get_assignments()

    if len(assignments) < 2:
        return mutant

    a, b = rng.sample(assignments, 2)

    a_cell = (a.day, a.time_slot_id, a.venue_id)
    b_cell = (b.day, b.time_slot_id, b.venue_id)

    mutant.move_assignment(a.match_id, *b_cell)
    mutant.move_assignment(b.match_id, *a_cell)

    return mutant


def move_mutation(schedule, config, mutation_rate, rng):

    mutant = schedule.clone()

    if rng.random() >= mutation_rate:
        return mutant

    assignments = mutant.get_assignments()
    
    if not assignments:
        return mutant

    a = rng.choice(assignments)

    mutant.move_assignment(
        a.match_id,
        rng.randint(1, config.number_of_days),
        rng.choice(config.time_slots).slot_id,
        rng.choice(config.venues).venue_id
    )

    return mutant