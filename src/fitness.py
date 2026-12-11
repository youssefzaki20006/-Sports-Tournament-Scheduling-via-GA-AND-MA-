
from src.constraints import (
    count_venue_conflicts,
    count_team_conflicts,
    count_rest_violations,
    calculate_time_imbalance
)


VENUE_WEIGHT = 100
TEAM_WEIGHT = 100
REST_WEIGHT = 10
BALANCE_WEIGHT = 5

MIN_REST_HOURS = 24


def evaluate_schedule(matches, schedule, config):
    """
    Evaluate a tournament schedule and return
    all constraint violations and fitness score.
    """

    
    venue_conflicts = count_venue_conflicts(
        matches,
        schedule
    )

    
    team_conflicts = count_team_conflicts(
        matches,
        schedule
    )

    
    rest_violations = count_rest_violations(
        matches,
        schedule,
        config.time_slots,
        MIN_REST_HOURS
    )


    time_imbalance = calculate_time_imbalance(
        matches,
        schedule,
        config.teams,
        config.time_slots
    )

    
    penalty = (
        VENUE_WEIGHT * venue_conflicts
        + TEAM_WEIGHT * team_conflicts
        + REST_WEIGHT * rest_violations
        + BALANCE_WEIGHT * time_imbalance
    )

    
    fitness = 1 / (1 + penalty)

    return {
        "venue_conflicts": venue_conflicts,
        "team_conflicts": team_conflicts,
        "rest_violations": rest_violations,
        "time_imbalance": time_imbalance,
        "penalty": penalty,
        "fitness": fitness
    }


def calculate_fitness(matches, schedule, config):
    """
    Return only the fitness score.

    This function is intended to be used by GA and MA.
    """

    result = evaluate_schedule(
        matches,
        schedule,
        config
    )

    return result["fitness"]

