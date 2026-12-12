import random
from collections import Counter
from src.operators import roulette_wheel_selection

rng = random.Random(42)

population = ["A", "B", "C"]
fitnesses = [0.1, 0.3, 0.6]

results = Counter()

for _ in range(10000):
    parent = roulette_wheel_selection(
        population, fitnesses, rng
    )

    results[parent] += 1

for parent in population:
    percentage = results[parent] / 10000 * 100

    print(f"{parent}: {percentage:.2f}%")
    
    
from src import Schedule, ScheduleAssignment, Match
from src.operators import single_point_crossover

print("\nSingle-Point Crossover Test:")

rng = random.Random(42)

matches = [
    Match(i, 1, i + 1)
    for i in range(1, 7)
]

parent1 = Schedule()
parent2 = Schedule()

for match in matches:

    parent1.add_assignment(
        ScheduleAssignment(match.match_id, 1, 1, 1)
    )

    parent2.add_assignment(
        ScheduleAssignment(match.match_id, 2, 2, 2)
    )

child = single_point_crossover(
    parent1, parent2, matches, rng
)

for assignment in child.get_assignments():
    print(
        f"Match {assignment.match_id}: "
        f"Day {assignment.day}"
    )

assert len(child.get_assignments()) == len(matches)

print("Crossover test passed!")


from src.operators import swap_mutation, move_mutation
from src import load_config

config = load_config("data/tournament_8.json")

print("\nSwap Mutation Test:")

original = Schedule()

original.add_assignment(
    ScheduleAssignment(1, 1, 1, 1)
)

original.add_assignment(
    ScheduleAssignment(2, 2, 2, 2)
)

mutant = swap_mutation(
    original, config, 1.0, random.Random(42)
)

m1 = mutant.get_assignment(1)
m2 = mutant.get_assignment(2)

o1 = original.get_assignment(1)
o2 = original.get_assignment(2)

assert m1 is not None
assert m2 is not None
assert o1 is not None
assert o2 is not None

assert m1.day == 2
assert m2.day == 1

assert o1.day == 1
assert o2.day == 2

assert len(mutant.get_assignments()) == 2

for a in mutant.get_assignments():
    print(f"Match {a.match_id}: Day {a.day}")

print("Swap mutation test passed!")


print("\nMove Mutation Test:")

mutant = move_mutation(
    original, config, 1.0, random.Random(42)
)

def get_cells(schedule):
    return {
        a.match_id: (a.day, a.time_slot_id, a.venue_id)
        for a in schedule.get_assignments()
    }

before = get_cells(original)
after = get_cells(mutant)

assert before.keys() == after.keys()

changed = sum(
    before[i] != after[i]
    for i in before
)

assert changed == 1

assert before == {
    1: (1, 1, 1),
    2: (2, 2, 2)
}

print("Before:", before)
print("After:", after)

print("Move mutation test passed!")