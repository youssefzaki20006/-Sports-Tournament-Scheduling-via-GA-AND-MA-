import csv
import os
from collections import defaultdict

import matplotlib
from matplotlib.figure import Figure

from src.fitness import evaluate_schedule


def _lookups(config):
    teams = {t.team_id: t.name for t in config.teams}
    venues = {v.venue_id: v.name for v in config.venues}
    slots = {s.slot_id: s for s in config.time_slots}
    return teams, venues, slots


def _short(name):
    # "Team 7" -> "T7" so the text fits inside the calendar cells
    return name.replace("Team ", "T")


def schedule_rows(matches, schedule, config):
    

    teams, venues, slots = _lookups(config)
    match_lookup = {m.match_id: m for m in matches}

    rows = []
    for a in schedule.get_assignments():
        m = match_lookup[a.match_id]
        slot = slots[a.time_slot_id]
        rows.append({
            "match_id": a.match_id,
            "day": a.day,
            "time": f"{slot.start_time}-{slot.end_time}",
            "slot_id": a.time_slot_id,
            "venue": venues[a.venue_id],
            "venue_id": a.venue_id,
            "home": teams[m.team1_id],
            "away": teams[m.team2_id],
        })

    rows.sort(key=lambda r: (r["day"], r["slot_id"], r["venue_id"]))
    return rows


def print_schedule(matches, schedule, config):
    print(f"{'Day':>4}  {'Time':<12}{'Venue':<10}Match")
    for r in schedule_rows(matches, schedule, config):
        print(f"{r['day']:>4}  {r['time']:<12}{r['venue']:<10}"
              f"{r['home']} vs {r['away']}")


def save_schedule_csv(matches, schedule, config, path):
    rows = schedule_rows(matches, schedule, config)
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["day", "time", "venue", "home", "away"],
            extrasaction="ignore"
        )
        writer.writeheader()
        writer.writerows(rows)


def plot_calendar(matches, schedule, config, title="Tournament calendar"):

    teams, venues, slots = _lookups(config)
    match_lookup = {m.match_id: m for m in matches}

    columns = [(s.slot_id, v.venue_id)
               for s in config.time_slots for v in config.venues]
    days = list(range(1, config.number_of_days + 1))

    # what is in each cell, and which teams play at each (day, slot)
    cells = defaultdict(list)
    playing = defaultdict(list)
    for a in schedule.get_assignments():
        m = match_lookup[a.match_id]
        cells[(a.day, a.time_slot_id, a.venue_id)].append(m)
        playing[(a.day, a.time_slot_id)] += [m.team1_id, m.team2_id]

    fig = Figure(figsize=(max(6, 1.4 * len(columns)),
                          max(3, 0.45 * len(days) + 1.2)))
    ax = fig.add_subplot(111)

    for r, day in enumerate(days):
        for c, (slot_id, venue_id) in enumerate(columns):
            here = cells.get((day, slot_id, venue_id), [])

            if not here:
                color, text = "#f2f2f2", ""
            else:
                text = "\n".join(f"{_short(teams[m.team1_id])} v "
                                 f"{_short(teams[m.team2_id])}" for m in here)
                busy = playing[(day, slot_id)]
                team_clash = any(busy.count(t) > 1 for m in here
                                 for t in (m.team1_id, m.team2_id))
                if len(here) > 1:
                    color = "#f4a6a6"        # venue conflict
                elif team_clash:
                    color = "#f9d29d"        # team plays twice at once
                else:
                    color = "#b9dcf2" if slot_id % 2 else "#c8e6c0"

            ax.add_patch(matplotlib.patches.Rectangle(
                (c, r), 1, 1, facecolor=color, edgecolor="white"))
            ax.text(c + 0.5, r + 0.5, text, ha="center", va="center",
                    fontsize=7)

    ax.set_xlim(0, len(columns))
    ax.set_ylim(len(days), 0)
    ax.set_xticks([c + 0.5 for c in range(len(columns))])
    ax.set_xticklabels(
        [f"{slots[s].start_time}\n{venues[v]}" for s, v in columns],
        fontsize=7)
    ax.set_yticks([r + 0.5 for r in range(len(days))])
    ax.set_yticklabels([f"Day {d}" for d in days], fontsize=7)
    ax.tick_params(length=0)
    ax.set_title(title)
    for side in ax.spines.values():
        side.set_visible(False)
    fig.tight_layout()
    return fig


def plot_team_view(matches, schedule, config, title="Schedule per team"):

    teams, venues, slots = _lookups(config)
    match_lookup = {m.match_id: m for m in matches}
    days = list(range(1, config.number_of_days + 1))
    team_ids = [t.team_id for t in config.teams]

    games = defaultdict(list)    # (team, day) -> [(slot, opponent)]
    for a in schedule.get_assignments():
        m = match_lookup[a.match_id]
        games[(m.team1_id, a.day)].append((a.time_slot_id, m.team2_id))
        games[(m.team2_id, a.day)].append((a.time_slot_id, m.team1_id))

    fig = Figure(figsize=(max(6, 0.8 * len(days) + 1.5),
                          max(3, 0.35 * len(team_ids) + 1.2)))
    ax = fig.add_subplot(111)

    for r, team_id in enumerate(team_ids):
        for c, day in enumerate(days):
            here = sorted(games.get((team_id, day), []))

            if not here:
                color, text = "#f2f2f2", ""
            else:
                text = "\n".join(
                    f"{_short(teams[opp])} {slots[s].start_time}"
                    for s, opp in here)
                if len(here) > 1:
                    color = "#f4a6a6"
                else:
                    color = "#b9dcf2" if here[0][0] % 2 else "#c8e6c0"

            ax.add_patch(matplotlib.patches.Rectangle(
                (c, r), 1, 1, facecolor=color, edgecolor="white"))
            ax.text(c + 0.5, r + 0.5, text, ha="center", va="center",
                    fontsize=6)

    ax.set_xlim(0, len(days))
    ax.set_ylim(len(team_ids), 0)
    ax.set_xticks([c + 0.5 for c in range(len(days))])
    ax.set_xticklabels([f"Day {d}" for d in days], fontsize=7)
    ax.set_yticks([r + 0.5 for r in range(len(team_ids))])
    ax.set_yticklabels([teams[t] for t in team_ids], fontsize=7)
    ax.tick_params(length=0)
    ax.set_title(title)
    for side in ax.spines.values():
        side.set_visible(False)
    fig.tight_layout()
    return fig


def plot_convergence(histories):

    fig = Figure(figsize=(5 * max(1, len(histories)), 4))

    if not histories:
        ax = fig.add_subplot(111)
        ax.text(0.5, 0.5, "Run GA or MA to see the convergence plot",
                ha="center", va="center")
        ax.axis("off")
        return fig

    colors = {"GA": "#1f77b4", "MA": "#d62728"}
    for i, (name, history) in enumerate(histories.items(), start=1):
        penalties = [1 / f - 1 for f in history]
        ax = fig.add_subplot(1, len(histories), i)
        ax.plot(range(len(penalties)), penalties, linewidth=2,
                color=colors.get(name))
        ax.set_xlabel("Generation")
        ax.set_ylabel("Best penalty (lower is better)")
        ax.set_title(f"{name}: final penalty {penalties[-1]:.0f}")
        ax.grid(alpha=0.3)

    fig.tight_layout()
    return fig


def save_figure(fig, path):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    fig.savefig(path, dpi=150)


def violations_text(matches, schedule, config):
    """Short text summary of the score of a schedule."""
    s = evaluate_schedule(matches, schedule, config)
    return (f"Venue conflicts: {s['venue_conflicts']}\n"
            f"Team conflicts:  {s['team_conflicts']}\n"
            f"Rest violations: {s['rest_violations']}\n"
            f"Time imbalance:  {s['time_imbalance']:.1f}\n"
            f"Total penalty:   {s['penalty']:.1f}\n"
            f"Fitness:         {s['fitness']:.6f}")
