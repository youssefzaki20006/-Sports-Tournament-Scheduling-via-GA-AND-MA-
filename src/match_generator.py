
from itertools import combinations

from .models import Match, Team


def generate_round_robin(teams: list[Team]) -> list[Match]:

    if len(teams) < 2:
        raise ValueError("At least 2 teams are required")

    team_ids = [team.team_id for team in teams]

    if len(team_ids) != len(set(team_ids)):
        raise ValueError("Team IDs must be unique")

    matches = []

    for match_id, (team1, team2) in enumerate(
        combinations(teams, 2),
        start=1
    ):
        match = Match(
            match_id=match_id,
            team1_id=team1.team_id,
            team2_id=team2.team_id
        )

        matches.append(match)

    return matches
