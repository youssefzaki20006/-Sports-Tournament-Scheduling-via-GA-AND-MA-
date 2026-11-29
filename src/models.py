from dataclasses import dataclass


@dataclass
class Team:
    team_id: int
    name: str


@dataclass
class Venue:
    venue_id: int
    name: str


@dataclass
class TimeSlot:
    slot_id: int
    start_time: str
    end_time: str


@dataclass
class Match:
    match_id: int
    team1_id: int
    team2_id: int


@dataclass
class ScheduleAssignment:
    match_id: int
    day: int
    time_slot_id: int
    venue_id: int
