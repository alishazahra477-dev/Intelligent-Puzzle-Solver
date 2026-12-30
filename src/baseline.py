from dataclasses import dataclass
import time
from typing import Optional

from src.board import SudokuBoard


@dataclass
class SearchStats:
    """Tracks search effort and outcome for a solver run."""

    solved: bool
    steps: int
    backtracks: int
    elapsed_ms: float
    board: Optional[SudokuBoard] = None


def solve_backtracking(board: SudokuBoard) -> SearchStats:
    """Solve a SudokuBoard using baseline chronological backtracking search."""
    start_time = time.perf_counter()
    working = board.clone()
    steps = 0
    backtracks = 0

    if working.has_conflicts():
        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        return SearchStats(
            solved=False,
            steps=steps,
            backtracks=backtracks,
            elapsed_ms=elapsed_ms,
            board=working,
        )

    def _backtrack() -> bool:
        nonlocal steps, backtracks

        empty = working.find_empty()
        if empty is None:
            return True

        row, col = empty
        for val in range(1, 10):
            steps += 1
            if working.is_valid_placement(row, col, val):
                working.set(row, col, val)
                if _backtrack():
                    return True
                working.clear(row, col)
                backtracks += 1

        return False

    is_solved = _backtrack()
    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    return SearchStats(
        solved=is_solved,
        steps=steps,
        backtracks=backtracks,
        elapsed_ms=elapsed_ms,
        board=working,
    )
