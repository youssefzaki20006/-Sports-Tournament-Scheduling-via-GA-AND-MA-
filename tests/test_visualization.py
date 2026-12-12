"""Check the calendar, team view, table and CSV export (Person 6)."""

import csv
import os
import tempfile

from src import load_config, generate_round_robin, generate_circle_baseline
from src.ga import run_ga
from src import visualization as vis

config = load_config(os.path.join("data", "tournament_8.json"))
matches = generate_round_robin(config.teams)
schedule = run_ga(matches, config, generations=10, seed=1)["best_schedule"]
baseline = generate_circle_baseline(
    matches, config.venues, config.time_slots, config.number_of_days)


def test_rows_cover_every_match():
    rows = vis.schedule_rows(matches, schedule, config)
    assert len(rows) == len(matches)


def test_calendar_and_team_view_are_created():
    for schedule_to_draw in (schedule, baseline):
        assert vis.plot_calendar(matches, schedule_to_draw, config) is not None
        assert vis.plot_team_view(matches, schedule_to_draw, config) is not None


def test_convergence_plot_with_and_without_data():
    assert vis.plot_convergence({}) is not None
    assert vis.plot_convergence({"GA": [0.001, 0.002]}) is not None


def test_csv_export():
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "schedule.csv")
        vis.save_schedule_csv(matches, schedule, config, path)
        with open(path) as f:
            assert len(list(csv.DictReader(f))) == len(matches)


if __name__ == "__main__":
    test_rows_cover_every_match()
    test_calendar_and_team_view_are_created()
    test_convergence_plot_with_and_without_data()
    test_csv_export()
    print("Visualization tests passed.")
