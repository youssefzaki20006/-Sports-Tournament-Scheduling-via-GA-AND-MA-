import streamlit as st
import matplotlib.pyplot as plt

from src.data_generator import generate_config
from src.match_generator import generate_round_robin
from src.ga import run_ga
from src.ma import run_ma
from src.fitness import evaluate_schedule

st.set_page_config(
    page_title="Sports Tournament Scheduler",
    page_icon="🏆",
    layout="wide"
)

def run_algorithms(matches, config, algorithm,
                   parameters, ls_iterations, ls_individuals):

    results = {}

    if algorithm in ["GA", "GA & MA"]:

        results["GA"] = run_ga(
            matches,
            config,
            **parameters
        )

    if algorithm in ["MA", "GA & MA"]:

        results["MA"] = run_ma(
            matches,
            config,
            **parameters,
            ls_iterations=ls_iterations,
            ls_individuals=ls_individuals
        )

    return results


def build_schedule_table(schedule, matches, config):

    teams = {
        team.team_id: team.name
        for team in config.teams
    }

    venues = {
        venue.venue_id: venue.name
        for venue in config.venues
    }

    time_slots = {
        slot.slot_id: slot
        for slot in config.time_slots
    }

    match_map = {
        match.match_id: match
        for match in matches
    }

    rows = []

    for assignment in schedule.get_assignments():

        match = match_map[assignment.match_id]
        slot = time_slots[assignment.time_slot_id]

        rows.append({
            "Match ID": assignment.match_id,
            "Day": assignment.day,
            "Start Time": slot.start_time,
            "End Time": slot.end_time,
            "Venue": venues[assignment.venue_id],
            "Team 1": teams[match.team1_id],
            "Team 2": teams[match.team2_id]
        })

    rows.sort(
        key=lambda row: (
            row["Day"],
            row["Start Time"],
            row["Venue"]
        )
    )

    return rows


def plot_convergence(results):

    fig, ax = plt.subplots(figsize=(10, 4))

    colors = {
        "GA": "#2563eb",
        "MA": "#16a34a"
    }

    for method, result in results.items():

        history = result["history"]

        ax.plot(
            range(len(history)),
            history,
            label=method,
            color=colors[method],
            linewidth=2
        )

    ax.set_title("Fitness Convergence")
    ax.set_xlabel("Generation")
    ax.set_ylabel("Best Fitness So Far")

    ax.grid(alpha=0.2)
    ax.legend()

    fig.tight_layout()

    return fig


st.title("🏆 Sports Tournament Scheduler")

st.caption(
    "Tournament Scheduling using Genetic "
    "and Memetic Algorithms"
)

st.sidebar.header("Tournament Configuration")

num_teams = st.sidebar.number_input(
    "Number of Teams",
    min_value=2,
    max_value=32,
    value=8,
    step=1
)

num_venues = st.sidebar.number_input(
    "Number of Venues",
    min_value=1,
    max_value=16,
    value=2,
    step=1
)

slots_per_day = st.sidebar.number_input(
    "Time Slots per Day",
    min_value=1,
    max_value=4,
    value=2,
    step=1
)

tournament_format = st.sidebar.selectbox(
    "Tournament Format",
    ["Round Robin"]
)

extra_days = st.sidebar.number_input(
    "Extra Days",
    min_value=0,
    max_value=30,
    value=0,
    step=1
)

st.sidebar.divider()

st.sidebar.header("Algorithm Settings")

algorithm = st.sidebar.selectbox(
    "Select Algorithm",
    ["GA", "MA", "GA & MA"]
)

population_size = st.sidebar.number_input(
    "Population Size",
    min_value=10,
    max_value=200,
    value=50,
    step=10
)

generations = st.sidebar.number_input(
    "Generations",
    min_value=10,
    max_value=500,
    value=100,
    step=10
)

mutation_rate = st.sidebar.slider(
    "Mutation Rate",
    min_value=0.0,
    max_value=1.0,
    value=0.1,
    step=0.05
)

crossover_rate = st.sidebar.slider(
    "Crossover Rate",
    min_value=0.0,
    max_value=1.0,
    value=0.8,
    step=0.05
)

with st.sidebar.expander("Advanced Settings"):

    selection_method = st.selectbox(
        "Parent Selection",
        ["tournament", "roulette"]
    )

    crossover_method = st.selectbox(
        "Crossover Method",
        ["uniform", "single_point"]
    )

    mutation_method = st.selectbox(
        "Mutation Method",
        ["hybrid", "swap", "move"]
    )

    elite_size = st.number_input(
        "Elite Size",
        min_value=0,
        max_value=population_size - 1,
        value=2,
        step=1
    )

    seed = st.number_input(
        "Random Seed",
        min_value=0,
        value=42,
        step=1
    )
    
ls_iterations = 50
ls_individuals = 3

if algorithm in ["MA", "GA & MA"]:

    with st.sidebar.expander("Local Search Settings"):

        ls_iterations = st.number_input(
            "Local Search Iterations",
            min_value=1,
            max_value=200,
            value=50,
            step=1
        )

        ls_individuals = st.number_input(
            "Local Search Individuals",
            min_value=1,
            max_value=population_size,
            value=3,
            step=1
        )
        
st.sidebar.divider()

generate_button = st.sidebar.button(
    "Generate Schedule",
    type="primary",
    width="stretch"
)

try:
    config = generate_config(
        num_teams=num_teams,
        num_venues=num_venues,
        slots_per_day=slots_per_day,
        extra_days=extra_days
    )

except ValueError as e:
    st.error(str(e))
    st.stop()

st.subheader("Tournament Overview")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Teams", len(config.teams))

col2.metric("Venues", len(config.venues))

col3.metric("Total Matches", config.total_matches())

col4.metric(
    "Daily Capacity",
    len(config.venues) * len(config.time_slots)
)

col5.metric("Tournament Days", config.number_of_days)

st.divider()

st.header("Tournament Results")

if generate_button:

    matches = generate_round_robin(config.teams)

    parameters = {
        "population_size": population_size,
        "generations": generations,
        "mutation_rate": mutation_rate,
        "crossover_rate": crossover_rate,
        "elite_size": elite_size,
        "seed": seed,
        "selection_method": selection_method,
        "crossover_method": crossover_method,
        "mutation_method": mutation_method
    }

    with st.spinner("Generating tournament schedule..."):

        results = run_algorithms(
            matches,
            config,
            algorithm,
            parameters,
            ls_iterations,
            ls_individuals
        )
        
    st.session_state["tournament_run"] = {
        "results": results,
        "matches": matches,
        "config": config,
        "parameters": parameters,
        "algorithm": algorithm,
        "ls_iterations": ls_iterations,
        "ls_individuals": ls_individuals
    }       

if "tournament_run" in st.session_state:

    saved_run = st.session_state["tournament_run"]

    st.success("Schedule generated successfully!")

    st.caption(
        f"Last generated tournament: "
        f"{len(saved_run['config'].teams)} teams | "
        f"{saved_run['algorithm']}"
    )

    for method, result in saved_run["results"].items():

        st.subheader(method)

        schedule = result["best_schedule"]

        metrics = evaluate_schedule(
            saved_run["matches"],
            schedule,
            saved_run["config"]
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Penalty",
            f"{metrics['penalty']:.2f}"
        )

        col2.metric(
            "Fitness",
            f"{result['best_fitness']:.6f}"
        )

        col3.metric(
            "Execution Time",
            f"{result['time']:.3f} s"
        )
        
        st.markdown("#### Constraint Violations")

        v1, v2, v3, v4 = st.columns(4)

        v1.metric(
            "Venue Conflicts",
            metrics["venue_conflicts"]
        )

        v2.metric(
            "Team Conflicts",
            metrics["team_conflicts"]
        )

        v3.metric(
            "Rest Violations",
            metrics["rest_violations"]
        )

        v4.metric(
            "Time Imbalance",
            metrics["time_imbalance"]
        )
        
        st.markdown(f"#### {method} Tournament Schedule")

        schedule_table = build_schedule_table(
            schedule,
            saved_run["matches"],
            saved_run["config"]
        )

        st.dataframe(
            schedule_table,
            width="stretch",
            hide_index=True
        )

        st.caption(
            f"Total scheduled matches: {len(schedule_table)}"
        )

        st.divider()

    st.subheader("Fitness Convergence")

    fig = plot_convergence(saved_run["results"])

    st.pyplot(fig)

    plt.close(fig)

else:
    st.info(
        "Configure your tournament to generate a schedule."
    )