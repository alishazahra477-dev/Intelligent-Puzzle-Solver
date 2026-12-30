from pathlib import Path
import pytest

from src.baseline import solve_backtracking
from src.board import SudokuBoard
from src.csp_solver import solve_csp
from src.hints import get_next_hint

PUZZLES_PATH = Path("data/puzzles.json")


def test_puzzles_json_loads_expected_cases():
    puzzles = SudokuBoard.load_puzzles(PUZZLES_PATH)
    ids = {item["id"] for item in puzzles}
    assert {"easy_1", "medium_1", "hard_1", "invalid_duplicate", "unsolvable_1"}.issubset(ids)


@pytest.mark.parametrize("puzzle_id", ["easy_1", "medium_1", "hard_1"])
def test_solvable_puzzles_baseline_and_csp(puzzle_id: str):
    board = SudokuBoard.from_puzzle_id(puzzle_id, PUZZLES_PATH)
    original_grid = board.copy_grid()

    base_res = solve_backtracking(board)
    assert base_res.solved is True
    assert base_res.board is not None
    assert base_res.board.is_solved() is True
    assert board.copy_grid() == original_grid  # Original board stays untouched

    csp_res = solve_csp(board)
    assert csp_res.solved is True
    assert csp_res.board is not None
    assert csp_res.board.is_solved() is True
    assert csp_res.board.grid == base_res.board.grid
    assert csp_res.steps <= base_res.steps


def test_invalid_and_unsolvable_puzzles():
    invalid_board = SudokuBoard.from_puzzle_id("invalid_duplicate", PUZZLES_PATH)
    assert invalid_board.has_conflicts() is True
    assert solve_backtracking(invalid_board).solved is False
    assert solve_csp(invalid_board).solved is False
    assert get_next_hint(invalid_board) is None

    unsolvable_board = SudokuBoard.from_puzzle_id("unsolvable_1", PUZZLES_PATH)
    assert solve_backtracking(unsolvable_board).solved is False
    assert solve_csp(unsolvable_board).solved is False
    assert get_next_hint(unsolvable_board) is None


def test_hint_engine_valid_move_and_solved_board():
    easy_board = SudokuBoard.from_puzzle_id("easy_1", PUZZLES_PATH)
    hint = get_next_hint(easy_board)
    assert hint is not None
    assert easy_board.is_empty(hint.row, hint.col) is True
    assert easy_board.is_valid_placement(hint.row, hint.col, hint.value) is True
    assert hint.strategy != ""
    assert hint.reason != ""

    solved_res = solve_csp(easy_board)
    assert solved_res.board is not None
    assert get_next_hint(solved_res.board) is None
