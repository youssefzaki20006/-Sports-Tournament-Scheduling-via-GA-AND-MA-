
from dataclasses import dataclass, field
from datetime import datetime
import math

from .models import Team, Venue, TimeSlot


@dataclass
class TournamentConfig:
    teams: list[Team] = field(default_factory=list)
    venues: list[Venue] = field(default_factory=list)
    time_slots: list[TimeSlot] = field(default_factory=list)
    number_of_days: int = 1
    tournament_format: str = "round_robin"

    def total_matches(self) -> int:
        n = len(self.teams)
        return n * (n - 1) // 2

    def minimum_days_required(self) -> int:
        
        n = len(self.teams)
        rounds = n - 1 if n % 2 == 0 else n
        matches_per_round = n // 2
        capacity_per_day = len(self.venues) * len(self.time_slots)
        if capacity_per_day == 0:
            raise ValueError("At least one venue and time slot are required")    
        days_per_round = math.ceil(matches_per_round / capacity_per_day)
        return rounds * days_per_round

    def validate(self):

        if len(self.teams) < 2:
            raise ValueError("At least 2 teams are required")

        team_ids = [team.team_id for team in self.teams]

        if len(team_ids) != len(set(team_ids)):
            raise ValueError("Team IDs must be unique")

        for team in self.teams:
            if not team.name.strip():
                raise ValueError("Team names cannot be empty")

        if not self.venues:
            raise ValueError("At least 1 venue is required")

        venue_ids = [venue.venue_id for venue in self.venues]

        if len(venue_ids) != len(set(venue_ids)):
            raise ValueError("Venue IDs must be unique")

        for venue in self.venues:
            if not venue.name.strip():
                raise ValueError("Venue names cannot be empty")

        if not self.time_slots:
            raise ValueError("At least 1 time slot is required")

        slot_ids = [slot.slot_id for slot in self.time_slots]

        if len(slot_ids) != len(set(slot_ids)):
            raise ValueError("Time slot IDs must be unique")

        for slot in self.time_slots:
            try:
                start = datetime.strptime(
                    slot.start_time, "%H:%M"
                )
                end = datetime.strptime(
                    slot.end_time, "%H:%M"
                )
            except ValueError:
                raise ValueError(
                    "Time must use HH:MM format"
                )

            if end <= start:
                raise ValueError(
                    f"End time must be after start time "
                    f"for slot {slot.slot_id}"
                )

        sorted_slots = sorted(
            self.time_slots,
            key=lambda slot: datetime.strptime(
                slot.start_time, "%H:%M"
            )
        )

        for first, second in zip(sorted_slots, sorted_slots[1:]):
            first_end = datetime.strptime(first.end_time, "%H:%M")
            second_start = datetime.strptime(second.start_time, "%H:%M")

            if second_start < first_end:
                raise ValueError("Time slots must not overlap")
        
        if self.number_of_days < 1:
            raise ValueError("Number of days must be positive")

        matches_per_team = len(self.teams) - 1
        available_slots = self.number_of_days * len(self.time_slots)

        if available_slots < matches_per_team:
            raise ValueError(
                "Not enough time slots for each team to play "
                "all matches without conflicts"
            )

        capacity = (
            self.number_of_days
            * len(self.venues)
            * len(self.time_slots)
        )
    
        if capacity < self.total_matches():
            raise ValueError(
                f"Not enough capacity: {self.total_matches()} matches "
                f"need to be scheduled but only {capacity} "
                f"(day, slot, venue) combinations are available"
            )

        if self.tournament_format != "round_robin":
            raise ValueError(
                "Currently, only round_robin format is supported"
            )
