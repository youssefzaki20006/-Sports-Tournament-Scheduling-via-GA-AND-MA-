import math
from .config import TournamentConfig
from .models import Team, Venue, TimeSlot


MAX_SLOTS_PER_DAY = 4


def generate_config(
    num_teams: int,
    num_venues: int | None = None,
    slots_per_day: int = 2,
    number_of_days: int | None = None,
    extra_days: int = 0
) -> TournamentConfig:
    

    if num_teams < 2:
        raise ValueError("At least 2 teams are required")
    
    if extra_days < 0:
        raise ValueError("Extra days cannot be negative")
    
    if not 1 <= slots_per_day <= MAX_SLOTS_PER_DAY:
        raise ValueError(
            f"Slots per day must be between 1 and {MAX_SLOTS_PER_DAY}"
        )

    if num_venues is None:
        matches_per_round = num_teams // 2
        num_venues = math.ceil(matches_per_round / slots_per_day)

    if num_venues < 1:
        raise ValueError("At least 1 venue is required")

    teams = [
        Team(i, f"Team {i}")
        for i in range(1, num_teams + 1)
    ]

    venues = [
        Venue(i, f"Venue {i}")
        for i in range(1, num_venues + 1)
    ]

    time_slots = []

    for i in range(slots_per_day):
        start_hour = 12 + 3 * i
        time_slots.append(
            TimeSlot(
                i + 1,
                f"{start_hour:02d}:00",
                f"{start_hour + 2:02d}:00"
            )
        )

    config = TournamentConfig(
        teams=teams,
        venues=venues,
        time_slots=time_slots,
        number_of_days=1
    )

    if number_of_days is None:
        number_of_days = config.minimum_days_required() + extra_days

    config.number_of_days = number_of_days
    config.validate()

    return config
