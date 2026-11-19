import random

from .models import ScheduleAssignment
from .schedule import Schedule
from .schedule_generator import generate_initial_schedule


def generate_circle_baseline(
    matches,
    venues,
    time_slots,
    number_of_days
):

    return generate_initial_schedule(
        matches,
        venues,
        time_slots,
        number_of_days
    )


def generate_random_baseline(
    matches,
    venues,
    time_slots,
    number_of_days,
    seed=None
):
    

    if number_of_days <= 0:
        raise ValueError("Total days must be greater than zero")

    if not venues:
        raise ValueError("At least one venue is required")

    if not time_slots:
        raise ValueError("At least one time slot is required")

    cells = [
        (day, slot.slot_id, venue.venue_id)
        for day in range(1, number_of_days + 1)
        for slot in time_slots
        for venue in venues
    ]

    if len(cells) < len(matches):
        raise ValueError(
            f"Not enough capacity: {len(matches)} matches but only "
            f"{len(cells)} (day, slot, venue) combinations"
        )

    rng = random.Random(seed)
    chosen = rng.sample(cells, len(matches))

    schedule = Schedule()

    for match, (day, slot_id, venue_id) in zip(matches, chosen):
        schedule.add_assignment(
            ScheduleAssignment(
                match_id=match.match_id,
                day=day,
                time_slot_id=slot_id,
                venue_id=venue_id
            )
        )

    return schedule
