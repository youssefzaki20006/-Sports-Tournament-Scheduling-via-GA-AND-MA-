# Sports Tournament Scheduling via GA & MA

A Python-based tournament scheduling system using Genetic
Algorithm (GA) and Memetic Algorithm (MA).

## Project Objectives

- Minimize venue and team conflicts.
- Ensure fair rest periods between matches.
- Balance match time distribution.
- Compare GA and MA with baseline scheduling methods.

## Features

- Round-robin tournament scheduling.
- Circle and Random baselines.
- Configurable genetic operators and algorithm parameters.
- Local search using Hill Climbing.
- Performance evaluation and experimental comparisons.
- Interactive GUI using Streamlit.
- Schedule tables and fitness convergence plots.

## Requirements

- Python 3.12
- Streamlit
- Matplotlib

## Installation

```bash
pip install -r requirements.txt
```

## Running the Project

Run `run.py` using the Run button in VS Code.

Alternatively, use:

```bash
streamlit run app.py
```

## Project Structure

- `src/` - Core algorithms and scheduling modules.
- `data/` - Tournament configurations.
- `tests/` - Project tests.
- `results/` - Experimental results and plots.
- `app.py` - Streamlit interface.
- `run.py` - Application launcher.
- `experiments.py` - Parameter experiments.
- `analyze_experiments.py` - Results analysis.
- `final_experiments.py` - Final performance comparison.

## Technologies

Python, Streamlit, Matplotlib, JSON and CSV.

## Academic Project

Artificial Intelligence Course  
Faculty of Computers and Artificial Intelligence  
Helwan University

