# Intelligent-puzzle-solver
# Intelligent Puzzle Solver

A modular Python Sudoku solver and logic hint system comparing chronological backtracking against a Constraint Satisfaction Problem (CSP) solver using Minimum Remaining Values (MRV) and forward checking.

## Project Structure

- `data/puzzles.json`: Test puzzles (easy, medium, hard, invalid, unsolvable)
- `src/board.py`: `SudokuBoard` validation, candidate lookup, and JSON loader
- `src/baseline.py`: Chronological backtracking solver with search metrics
- `src/csp_solver.py`: CSP solver with MRV variable ordering and forward checking
- `src/hints.py`: Naked Single, Hidden Single, and CSP fallback hint engine
- `src/cli.py`: Command-line interface for listing, solving, comparing, and hints
- `tests/test_solver.py`: Unit and benchmark tests (`pytest`)

## Setup & Installation

1. Ensure **Python 3.12+** is installed.
2. Install `pytest`:
   `python -m pip install pytest`

## Running Tests

`python -m pytest -v`

## CLI Usage

- List puzzles: `python -m src.cli list`
- Solve a puzzle: `python -m src.cli solve easy_1 --solver csp`
- Compare solvers: `python -m src.cli compare medium_1`
- Get a hint: `python -m src.cli hint easy_1`
