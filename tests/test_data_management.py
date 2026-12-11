from pathlib import Path
from tempfile import TemporaryDirectory

from src import (
    generate_config,
    generate_round_robin,
    generate_circle_baseline,
    save_config,
    load_config,
    save_schedule,
    load_schedule,
    save_tournament,
    load_tournament,
)

from src.data_manager import save_json, load_json


def expect_value_error(function, *args, **kwargs):
    try:
        function(*args, **kwargs)
    except ValueError:
        return

    raise AssertionError("Expected ValueError")


def test_configuration():

    config = generate_config(
        num_teams=8,
        num_venues=2,
        slots_per_day=2
    )

    config.validate()

    assert len(config.teams) == 8
    assert len(config.venues) == 2
    assert len(config.time_slots) == 2
    assert config.total_matches() == 28
    assert config.number_of_days == 7

    expect_value_error(generate_config, num_teams=1)

    expect_value_error(
        generate_config,
        num_teams=8,
        num_venues=0
    )

    expect_value_error(
        generate_config,
        num_teams=8,
        slots_per_day=0
    )

    expect_value_error(
        generate_config,
        num_teams=8,
        slots_per_day=5
    )

    expect_value_error(
        generate_config,
        num_teams=8,
        extra_days=-1
    )

    expect_value_error(
        generate_config,
        num_teams=8,
        number_of_days=1
    )

    print("Configuration tests passed!")

    return config


def test_data_management(config, directory):

    matches = generate_round_robin(config.teams)

    schedule = generate_circle_baseline(
        matches,
        config.venues,
        config.time_slots,
        config.number_of_days
    )

    config_path = directory / "config.json"
    schedule_path = directory / "schedule.json"
    tournament_path = directory / "tournament.json"

    # Config save and load

    save_config(config, config_path)
    loaded_config = load_config(config_path)

    assert loaded_config == config

    print("Config save/load test passed!")

    # Schedule save and load

    save_schedule(schedule, schedule_path)
    loaded_schedule = load_schedule(schedule_path)

    assert (
        loaded_schedule.get_assignments()
        == schedule.get_assignments()
    )

    print("Schedule save/load test passed!")

    # Tournament save and load

    save_tournament(
        config, matches, schedule, tournament_path
    )

    loaded_config, loaded_matches, loaded_schedule = (
        load_tournament(tournament_path)
    )

    assert loaded_config == config
    assert loaded_matches == matches

    assert (
        loaded_schedule.get_assignments()
        == schedule.get_assignments()
    )

    print("Tournament save/load test passed!")

    return tournament_path


def test_invalid_data(tournament_path, directory):

    invalid_path = directory / "invalid.json"

    # Invalid JSON

    invalid_path.write_text(
        "{invalid json", encoding="utf-8"
    )

    expect_value_error(load_json, invalid_path)

    print("Invalid JSON test passed!")

    # Missing configuration fields

    save_json({}, invalid_path)

    expect_value_error(load_config, invalid_path)

    print("Invalid config test passed!")

    # Invalid schedule fields

    save_json([{"match_id": 1}], invalid_path)

    expect_value_error(load_schedule, invalid_path)

    print("Invalid schedule test passed!")

    # Duplicate team pairing

    data = load_json(tournament_path)

    data["matches"][1]["team1_id"] = (
        data["matches"][0]["team2_id"]
    )

    data["matches"][1]["team2_id"] = (
        data["matches"][0]["team1_id"]
    )

    save_json(data, invalid_path)

    expect_value_error(load_tournament, invalid_path)

    print("Duplicate team pairing test passed!")

    # Missing match

    data = load_json(tournament_path)
    data["matches"].pop()

    save_json(data, invalid_path)

    expect_value_error(load_tournament, invalid_path)

    print("Missing match test passed!")

    # Missing schedule assignment

    data = load_json(tournament_path)
    data["schedule"].pop()

    save_json(data, invalid_path)

    expect_value_error(load_tournament, invalid_path)

    print("Missing assignment test passed!")

    # Invalid day

    data = load_json(tournament_path)
    data["schedule"][0]["day"] = 0

    save_json(data, invalid_path)

    expect_value_error(load_tournament, invalid_path)

    print("Invalid day test passed!")

    # Unknown venue

    data = load_json(tournament_path)
    data["schedule"][0]["venue_id"] = 999

    save_json(data, invalid_path)

    expect_value_error(load_tournament, invalid_path)

    print("Unknown venue test passed!")

    # Unknown time slot

    data = load_json(tournament_path)
    data["schedule"][0]["time_slot_id"] = 999

    save_json(data, invalid_path)

    expect_value_error(load_tournament, invalid_path)

    print("Unknown time slot test passed!")


def main():

    config = test_configuration()

    with TemporaryDirectory() as temp_dir:

        directory = Path(temp_dir)

        tournament_path = test_data_management(
            config, directory
        )

        test_invalid_data(tournament_path, directory)

    print("\nAll data management tests passed!")


if __name__ == "__main__":
    main()