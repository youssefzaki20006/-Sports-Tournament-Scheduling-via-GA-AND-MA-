from src.fitness import calculate_fitness


def swap_matches(schedule, match_id_a, match_id_b):

    a = schedule.get_assignment(match_id_a)
    b = schedule.get_assignment(match_id_b)

    a_cell = (a.day, a.time_slot_id, a.venue_id)
    b_cell = (b.day, b.time_slot_id, b.venue_id)

    schedule.move_assignment(match_id_a, *b_cell)
    schedule.move_assignment(match_id_b, *a_cell)


def hill_climbing(schedule, matches, config, rng, iterations=50):
    """Improve a schedule by trying random swaps and keeping the good ones."""

    current = schedule.clone()
    current_fitness = calculate_fitness(matches, current, config)

    if len(matches) < 2:
        return current, current_fitness

    for _ in range(iterations):

        neighbour = current.clone()

        match_a, match_b = rng.sample(matches, 2)

        swap_matches(neighbour, match_a.match_id, match_b.match_id)

        neighbour_fitness = calculate_fitness(matches, neighbour, config)

        if neighbour_fitness > current_fitness:
            current = neighbour
            current_fitness = neighbour_fitness

    return current, current_fitness
