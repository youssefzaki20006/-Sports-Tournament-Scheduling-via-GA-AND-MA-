from src.fitness import calculate_fitness


def swap_matches(schedule, match_id_a, match_id_b):

    a = schedule.get_assignment(match_id_a)
    b = schedule.get_assignment(match_id_b)

    a_cell = (a.day, a.time_slot_id, a.venue_id)
    b_cell = (b.day, b.time_slot_id, b.venue_id)

    schedule.move_assignment(match_id_a, *b_cell)
    schedule.move_assignment(match_id_b, *a_cell)


def move_match(schedule, match_id, config, rng):
    

    schedule.move_assignment(
        match_id,
        rng.randint(1, config.number_of_days),
        rng.choice(config.time_slots).slot_id,
        rng.choice(config.venues).venue_id
    )


def hill_climbing(schedule, matches, config, rng, iterations=50,
                  neighbourhood="swap"):
    """Improve a schedule by trying random neighbours and keeping the good ones.

    neighbourhood: "swap"  - exchange the cells of two matches,
                   "move"  - move one match to a random cell,
                   "mixed" - pick one of the two moves at random.
    """

    if neighbourhood not in ("swap", "move", "mixed"):
        raise ValueError("Invalid local search neighbourhood")


    current = schedule.clone()
    current_fitness = calculate_fitness(matches, current, config)

    if len(matches) < 2:
        return current, current_fitness

    for _ in range(iterations):

        neighbour = current.clone()

        use_swap = (neighbourhood == "swap"
                    or (neighbourhood == "mixed" and rng.random() < 0.5))

        if use_swap:
            match_a, match_b = rng.sample(matches, 2)
            swap_matches(neighbour, match_a.match_id, match_b.match_id)
        else:
            move_match(neighbour, rng.choice(matches).match_id, config, rng)

        neighbour_fitness = calculate_fitness(matches, neighbour, config)

        if neighbour_fitness > current_fitness:
            current = neighbour
            current_fitness = neighbour_fitness

    return current, current_fitness
