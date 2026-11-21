import argparse
#test yousef ELmlegy /////////////////////
from tournament_engine import (
    generate_round_robin,
    generate_circle_baseline,
    generate_random_baseline,
    validate_schedule,
    validate_conflicts,
    load_config,
)


def print_schedule(title, schedule, matches, config):

    teams = {t.team_id: t.name for t in config.teams}
    venues = {v.venue_id: v.name for v in config.venues}
    slots = {s.slot_id: s for s in config.time_slots}
    match_lookup = {m.match_id: m for m in matches}

    print(f"\n===== {title} =====")

    ordered = sorted(
        schedule.get_assignments(),
        key=lambda a: (a.day, a.time_slot_id, a.venue_id)
    )

    for a in ordered:
        match = match_lookup[a.match_id]
        slot = slots[a.time_slot_id]

        print(
            f"Day {a.day:>2} | {slot.start_time}-{slot.end_time} | "
            f"{teams[match.team1_id]} vs {teams[match.team2_id]} | "
            f"{venues[a.venue_id]}"
        )


def report(title, schedule, matches, config):

    print_schedule(title, schedule, matches, config)

    errors = validate_schedule(
        matches,
        schedule,
        config.venues,
        config.time_slots,
        config.number_of_days,
        teams=config.teams
    )

    conflicts = validate_conflicts(matches, schedule)

    print(f"\nValidation errors : {len(errors)}")
    print(f"Conflicts         : {len(conflicts)}")

    for message in errors + conflicts:
        print(f"  - {message}")


def main():

    parser = argparse.ArgumentParser(
        description="Generate and validate the baseline tournament schedules"
    )

    parser.add_argument(
        "config",
        nargs="?",
        default="data/sample_tournament.json",
        help="path to the tournament setup file"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="seed for the random baseline"
    )

    args = parser.parse_args()

    config = load_config(args.config)
    matches = generate_round_robin(config.teams)

    print(
        f"{len(config.teams)} teams, {len(matches)} matches, "
        f"{config.number_of_days} days, {len(config.venues)} venues, "
        f"{len(config.time_slots)} slots/day"
    )

    circle = generate_circle_baseline(
        matches, config.venues, config.time_slots, config.number_of_days
    )

    report("CIRCLE METHOD BASELINE", circle, matches, config)

    random_schedule = generate_random_baseline(
        matches,
        config.venues,
        config.time_slots,
        config.number_of_days,
        seed=args.seed
    )

    report("RANDOM BASELINE", random_schedule, matches, config)


if __name__ == "__main__":
    main()
