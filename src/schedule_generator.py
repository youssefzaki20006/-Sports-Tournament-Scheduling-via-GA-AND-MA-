from .models import ScheduleAssignment
from .schedule import Schedule

import math

def circle_method_rounds(team_ids):
    

    ids = list(team_ids)

    if len(ids) < 2:
        raise ValueError("At least 2 teams are required")

    if len(ids) % 2 == 1:
        ids.append(None)
    

    size = len(ids)
    rounds = []

    for _ in range(size - 1):

        pairs = []

        for i in range(size // 2):
            a, b = ids[i], ids[size - 1 - i]

            if a is not None and b is not None:
                pairs.append((a, b))

        rounds.append(pairs)

        last = ids.pop()
        ids.insert(1, last)


    return rounds


def generate_initial_schedule(
    matches,
    venues,
    time_slots,
    number_of_days
):
    

    if number_of_days <= 0:
        raise ValueError("Total days must be greater than zero")

    if not venues:
        raise ValueError("At least one venue is required")

    if not time_slots:
        raise ValueError("At least one time slot is required")

    schedule = Schedule()

    if not matches:
        return schedule

    match_lookup = {
        frozenset((m.team1_id, m.team2_id)): m.match_id
        for m in matches
    }

    team_ids = sorted(
        {m.team1_id for m in matches}
        | {m.team2_id for m in matches}
    )

    cells = [
        (slot.slot_id, venue.venue_id)
        for slot in time_slots
        for venue in venues
    ]

    capacity_per_day = len(cells)

    day = 1

    for round_pairs in circle_method_rounds(team_ids):

        round_matches = [
            match_lookup[frozenset(pair)]
            for pair in round_pairs
            if frozenset(pair) in match_lookup
        ]

        if not round_matches:
            continue

        for index, match_id in enumerate(round_matches):

            match_day = day + index // capacity_per_day

            if match_day > number_of_days:
                raise ValueError(
                    "Not enough days: at least "
                    f"{_days_needed(team_ids, match_lookup, capacity_per_day)}"
                    f" days are needed, got {number_of_days}"
                )

            slot_id, venue_id = cells[index % capacity_per_day]

            schedule.add_assignment(
                ScheduleAssignment(
                    match_id=match_id,
                    day=match_day,
                    time_slot_id=slot_id,
                    venue_id=venue_id
                )
            )

        day += math.ceil(len(round_matches) / capacity_per_day)

    return schedule


def _days_needed(team_ids, match_lookup, capacity_per_day):
    total = 0

    for round_pairs in circle_method_rounds(team_ids):
        count = sum(
            1 for pair in round_pairs
            if frozenset(pair) in match_lookup
        )

        if count:
            total += math.ceil(count / capacity_per_day)

    return total
