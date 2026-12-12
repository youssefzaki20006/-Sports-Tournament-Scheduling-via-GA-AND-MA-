
import json
from dataclasses import asdict

from .models import (
    Team,
    Venue,
    TimeSlot,
    Match,
    ScheduleAssignment,
)
from .config import TournamentConfig
from .schedule import Schedule


REQUIRED_FIELDS = {
    "match_id",
    "day",
    "time_slot_id",
    "venue_id",
}

MATCH_FIELDS = {
    "match_id",
    "team1_id",
    "team2_id",
}


def save_json(data, file_path):
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def load_json(file_path):
    try:
        with open(file_path, "r", encoding="utf-8-sig") as file:
            return json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON file: {file_path} "
            f"(line {error.lineno}, column {error.colno}: {error.msg}). "
            "The file may be empty, cut off, or saved as HTML/text."
        ) from error


def save_schedule(schedule: Schedule, file_path):
    assignments_data = [
        asdict(assignment)
        for assignment in schedule.get_assignments()
    ]

    save_json(assignments_data, file_path)


def load_schedule(file_path) -> Schedule:
    assignments_data = load_json(file_path)

    if not isinstance(assignments_data, list):
        raise ValueError("Schedule data must be a list")

    schedule = Schedule()

    for item in assignments_data:

        if not isinstance(item, dict):
            raise ValueError(
                "Each assignment must be a dictionary"
            )

        if set(item.keys()) != REQUIRED_FIELDS:
            raise ValueError(
                "Assignment must contain exactly: "
                "match_id, day, time_slot_id, venue_id"
            )

        for field_name, value in item.items():
            if type(value) is not int:
                raise ValueError(
                    f"{field_name} must be an integer"
                )

        schedule.add_assignment(
            ScheduleAssignment(**item)
        )

    return schedule


def _build_config(config_data) -> TournamentConfig:

    if not isinstance(config_data, dict):
        raise ValueError("Config must be a dictionary")

    try:
        teams = [
            Team(
                team_id=item["team_id"],
                name=item["name"]
            )
            for item in config_data["teams"]
        ]

        venues = [
            Venue(
                venue_id=item["venue_id"],
                name=item["name"]
            )
            for item in config_data["venues"]
        ]

        time_slots = [
            TimeSlot(
                slot_id=item["slot_id"],
                start_time=item["start_time"],
                end_time=item["end_time"]
            )
            for item in config_data["time_slots"]
        ]

        config = TournamentConfig(
            teams=teams,
            venues=venues,
            time_slots=time_slots,
            number_of_days=config_data.get(
                "number_of_days", 1
            ),
            tournament_format=config_data.get(
                "tournament_format", "round_robin"
            ),
        )

    except (KeyError, TypeError) as error:
        raise ValueError(
            "Invalid tournament configuration data"
        ) from error

    config.validate()

    return config


def _config_to_dict(config: TournamentConfig) -> dict:
    return {
        "tournament_format": config.tournament_format,
        "number_of_days": config.number_of_days,
        "teams": [asdict(team) for team in config.teams],
        "venues": [asdict(venue) for venue in config.venues],
        "time_slots": [asdict(slot) for slot in config.time_slots],
    }


def load_config(file_path) -> TournamentConfig:

    return _build_config(load_json(file_path))


def save_config(config: TournamentConfig, file_path):
    config.validate()
    save_json(_config_to_dict(config), file_path)


def save_tournament(
        config: TournamentConfig,
        matches: list[Match],
        schedule: Schedule,
        file_path: str
    ):
        config.validate()

        tournament_data = {
            "config": _config_to_dict(config),

            "matches": [
                asdict(match)
                for match in matches
            ],

            "schedule": [
                asdict(assignment)
                for assignment in schedule.get_assignments()
            ],
        }

        save_json(tournament_data, file_path)



def load_tournament(file_path: str):

    raw = load_json(file_path)

    if not isinstance(raw, dict):
        raise ValueError(
            "Tournament data must be a dictionary"
        )

    required_sections = {"config", "matches", "schedule"}

    if not required_sections.issubset(raw.keys()):
        raise ValueError(
            "Tournament file must contain config, matches, and schedule"
        )


    config = _build_config(raw["config"])

    matches_data = raw["matches"]

    if not isinstance(matches_data, list):
        raise ValueError("Matches data must be a list")

    matches = []
    match_ids = set()
    team_pairs = set()
    team_ids = {team.team_id for team in config.teams}

    for item in matches_data:

        if not isinstance(item, dict):
            raise ValueError(
                "Each match must be a dictionary"
            )

        if set(item.keys()) != MATCH_FIELDS:
            raise ValueError(
                "Invalid match fields"
            )

        for value in item.values():
            if type(value) is not int:
                raise ValueError(
                    "Match fields must be integers"
                )

        match = Match(**item)

        if match.match_id in match_ids:
            raise ValueError(
                f"Duplicate match ID: {match.match_id}"
            )

        if match.team1_id == match.team2_id:
            raise ValueError(
                f"Match {match.match_id} cannot have the same team twice"
            )

        if (
            match.team1_id not in team_ids
            or match.team2_id not in team_ids
        ):
            raise ValueError(
                f"Match {match.match_id} contains an unknown team"
            )
        
        pair = tuple(sorted((match.team1_id, match.team2_id)))

        if pair in team_pairs:
            raise ValueError("Duplicate team pairing")

        team_pairs.add(pair)
        match_ids.add(match.match_id)
        matches.append(match)

    if len(matches) != config.total_matches():
        raise ValueError("Incorrect number of matches")

    schedule_data = raw["schedule"]

    if not isinstance(schedule_data, list):
        raise ValueError("Schedule data must be a list")

    schedule = Schedule()

    venue_ids = {
        venue.venue_id for venue in config.venues
    }

    slot_ids = {
        slot.slot_id for slot in config.time_slots
    }

    for item in schedule_data:

        if not isinstance(item, dict):
            raise ValueError(
                "Each assignment must be a dictionary"
            )

        if set(item.keys()) != REQUIRED_FIELDS:
            raise ValueError(
                "Invalid schedule assignment fields"
            )

        for field_name, value in item.items():
            if type(value) is not int:
                raise ValueError(
                    f"{field_name} must be an integer"
                )

        assignment = ScheduleAssignment(**item)

        if assignment.match_id not in match_ids:
            raise ValueError(
                f"Unknown match ID: {assignment.match_id}"
            )

        if not 1 <= assignment.day <= config.number_of_days:
            raise ValueError(
                f"Invalid day for match {assignment.match_id}"
            )

        if assignment.time_slot_id not in slot_ids:
            raise ValueError(
                f"Unknown time slot ID: {assignment.time_slot_id}"
            )

        if assignment.venue_id not in venue_ids:
            raise ValueError(
                f"Unknown venue ID: {assignment.venue_id}"
            )

        schedule.add_assignment(assignment)

    if len(schedule.get_assignments()) != len(matches):
        raise ValueError("Schedule does not contain all matches")

    return config, matches, schedule
