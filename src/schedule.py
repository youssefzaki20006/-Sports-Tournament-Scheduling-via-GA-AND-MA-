from copy import deepcopy

from .models import ScheduleAssignment


class Schedule:

    def __init__(self):
        self.assignments: list[ScheduleAssignment] = []
        self._by_match: dict[int, ScheduleAssignment] = {}

    def get_assignment(self, match_id: int):
        return self._by_match.get(match_id)
    
    def get_assignments(self):
            return list(self.assignments)

    def add_assignment(self, assignment: ScheduleAssignment):

        if assignment.match_id in self._by_match:
            raise ValueError(
                f"Match {assignment.match_id} already exists"
            )

        self.assignments.append(assignment)
        self._by_match[assignment.match_id] = assignment

    def remove_assignment(self, match_id: int):

        self.assignments = [
            assignment
            for assignment in self.assignments
            if assignment.match_id != match_id
        ]

        self._by_match.pop(match_id, None)

    def move_assignment(
        self,
        match_id: int,
        day: int,
        time_slot_id: int,
        venue_id: int
    ):

        assignment = self.get_assignment(match_id)

        if assignment is None:
            raise ValueError(f"Match {match_id} not found")

        assignment.day = day
        assignment.time_slot_id = time_slot_id
        assignment.venue_id = venue_id

    def clone(self):
        return deepcopy(self)
