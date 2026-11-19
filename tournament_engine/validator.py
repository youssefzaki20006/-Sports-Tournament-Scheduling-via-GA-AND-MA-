
def validate_schedule(
    matches,
    schedule,
    venues,
    time_slots,
    number_of_days=None,
    *,
    teams
):
    errors = []

    team_ids = [team.team_id for team in teams]
    team_id_set = set(team_ids)

    if len(team_ids) != len(team_id_set):
        errors.append("Duplicate team IDs in tournament")

    expected_ids = [match.match_id for match in matches]
    expected_set = set(expected_ids)

    if len(expected_ids) != len(expected_set):
        errors.append("Duplicate match IDs in tournament")

    for match in matches:

        if match.team1_id == match.team2_id:
            errors.append(
                f"Match {match.match_id}: "
                "A team cannot play against itself"
            )

        if match.team1_id not in team_id_set:
            errors.append(
                f"Match {match.match_id}: "
                f"Unknown team ID {match.team1_id}"
            )

        if match.team2_id not in team_id_set:
            errors.append(
                f"Match {match.match_id}: "
                f"Unknown team ID {match.team2_id}"
            )

    assignments = schedule.get_assignments()

    scheduled_ids = [
        assignment.match_id
        for assignment in assignments
    ]

    scheduled_set = set(scheduled_ids)

    missing = expected_set - scheduled_set

    if missing:
        errors.append(f"Missing matches: {sorted(missing)}")

    if len(scheduled_ids) != len(scheduled_set):
        errors.append("Duplicate assignments found")

    unknown = scheduled_set - expected_set

    if unknown:
        errors.append(f"Unknown matches: {sorted(unknown)}")

    venue_ids = {venue.venue_id for venue in venues}
    slot_ids = {slot.slot_id for slot in time_slots}

    for assignment in assignments:

        if assignment.venue_id not in venue_ids:
            errors.append(
                f"Unknown venue ID: {assignment.venue_id}"
            )

        if assignment.time_slot_id not in slot_ids:
            errors.append(
                f"Unknown time slot ID: {assignment.time_slot_id}"
            )

        if assignment.day < 1:
            errors.append(
                f"Invalid day for match {assignment.match_id}"
            )

        elif (
            number_of_days is not None
            and assignment.day > number_of_days
        ):
            errors.append(
                f"Day exceeds tournament duration for match "
                f"{assignment.match_id}"
            )

    return errors


def validate_conflicts(matches, schedule):
    
    errors = []

    match_lookup = {match.match_id: match for match in matches}

    team_usage = {}
    venue_usage = {}

    for assignment in schedule.get_assignments():

        match = match_lookup.get(assignment.match_id)

        if match is None:
            continue  

        when = (assignment.day, assignment.time_slot_id)

        for team_id in (match.team1_id, match.team2_id):
            team_usage.setdefault((team_id, when), []).append(match.match_id)

        venue_usage.setdefault(
            (assignment.venue_id, when), []
        ).append(match.match_id)

    for (team_id, (day, slot_id)), ids in sorted(team_usage.items()):
        if len(ids) > 1:
            errors.append(
                f"Team {team_id} plays matches {sorted(ids)} "
                f"at the same time (day {day}, slot {slot_id})"
            )

    for (venue_id, (day, slot_id)), ids in sorted(venue_usage.items()):
        if len(ids) > 1:
            errors.append(
                f"Venue {venue_id} hosts matches {sorted(ids)} "
                f"at the same time (day {day}, slot {slot_id})"
            )

    return errors
