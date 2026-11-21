
from collections import defaultdict


def count_venue_conflicts(matches, schedule):
    """
    Count pairs of matches assigned to the same venue
    at the same day and time slot.
    """

    venue_usage = defaultdict(list)

    for assignment in schedule.get_assignments():

        venue_key = (
            assignment.day,
            assignment.time_slot_id,
            assignment.venue_id
        )

        venue_usage[venue_key].append(assignment.match_id)

    conflicts = 0

    for match_ids in venue_usage.values():
        n = len(match_ids)

        if n > 1:
            conflicts += n * (n - 1) // 2

    return conflicts


def count_team_conflicts(matches, schedule):
    """
    Count pairs of matches where the same team
    plays in the same day and time slot.
    """

    match_lookup = {
        match.match_id: match
        for match in matches
    }

    team_usage = defaultdict(list)

    for assignment in schedule.get_assignments():

        match = match_lookup.get(assignment.match_id)

        if match is None:
            continue

        when = (
            assignment.day,
            assignment.time_slot_id
        )

        team_usage[(match.team1_id, when)].append(
            assignment.match_id
        )

        team_usage[(match.team2_id, when)].append(
            assignment.match_id
        )

    conflicts = 0

    for match_ids in team_usage.values():
        n = len(match_ids)

        if n > 1:
            conflicts += n * (n - 1) // 2

    return conflicts


def _time_to_minutes(time_string):
    """
    Convert HH:MM into minutes.
    """

    hours, minutes = map(int, time_string.split(":"))

    return hours * 60 + minutes


def count_rest_violations(
    matches,
    schedule,
    time_slots,
    min_rest_hours=24
):
    """
    Count consecutive matches where a team
    gets less than the required rest period.
    """

    match_lookup = {
        match.match_id: match
        for match in matches
    }

    slot_lookup = {
        slot.slot_id: slot
        for slot in time_slots
    }

    team_matches = defaultdict(list)

    for assignment in schedule.get_assignments():

        match = match_lookup.get(assignment.match_id)
        slot = slot_lookup.get(assignment.time_slot_id)

        if match is None or slot is None:
            continue

        start_time = (
            (assignment.day - 1) * 24 * 60
            + _time_to_minutes(slot.start_time)
        )

        end_time = (
            (assignment.day - 1) * 24 * 60
            + _time_to_minutes(slot.end_time)
        )

        for team_id in (match.team1_id, match.team2_id):

            team_matches[team_id].append(
                (start_time, end_time, match.match_id)
            )

    violations = 0

    required_rest = min_rest_hours * 60

    for matches_list in team_matches.values():

        matches_list.sort(key=lambda item: item[0])

        for i in range(len(matches_list) - 1):

            current_match = matches_list[i]
            next_match = matches_list[i + 1]

            current_end = current_match[1]
            next_start = next_match[0]

            rest_minutes = next_start - current_end

            if rest_minutes < required_rest:
                violations += 1

    return violations


def calculate_time_imbalance(
    matches,
    schedule,
    teams,
    time_slots
):
    """
    Measure how unevenly game times are distributed
    among teams.

    Lower values indicate better balance.
    """

    if not time_slots or not teams:
        return 0

    match_lookup = {
        match.match_id: match
        for match in matches
    }

    slot_ids = [slot.slot_id for slot in time_slots]

    team_slot_counts = {
        team.team_id: {
            slot_id: 0
            for slot_id in slot_ids
        }
        for team in teams
    }

    for assignment in schedule.get_assignments():

        match = match_lookup.get(assignment.match_id)

        if match is None:
            continue

        if assignment.time_slot_id not in slot_ids:
            continue

        for team_id in (match.team1_id, match.team2_id):

            if team_id in team_slot_counts:
                team_slot_counts[team_id][
                    assignment.time_slot_id
                ] += 1

    imbalance = 0.0

    for counts in team_slot_counts.values():

        total_matches = sum(counts.values())

        if total_matches == 0:
            continue

        expected = total_matches / len(slot_ids)

        for count in counts.values():

            imbalance += abs(count - expected)

    return imbalance


