from dataclasses import dataclass
from typing import Dict, List, Optional

from src.board import Coord, SudokuBoard
from src.csp_solver import solve_csp


@dataclass
class Hint:
    """Represents a human-readable Sudoku hint for a single cell."""

    row: int
    col: int
    value: int
    strategy: str
    reason: str


def _all_candidate_maps(board: SudokuBoard) -> Dict[Coord, List[int]]:
    """Return candidate digits for every empty cell on the board."""
    return {
        (r, c): board.candidates(r, c)
        for r, c in board.empty_cells()
    }


def _find_naked_single(board: SudokuBoard, cand_map: Dict[Coord, List[int]]) -> Optional[Hint]:
    """Find an empty cell that has exactly one valid candidate digit."""
    for (r, c), cands in sorted(cand_map.items()):
        if len(cands) == 1:
            val = cands[0]
            return Hint(
                row=r,
                col=c,
                value=val,
                strategy="Naked Single",
                reason=f"Cell ({r + 1}, {c + 1}) has only one legal candidate remaining: {val}.",
            )
    return None


def _find_hidden_single(board: SudokuBoard, cand_map: Dict[Coord, List[int]]) -> Optional[Hint]:
    """Find a digit that can appear in only one empty cell within a row, column, or 3x3 box."""
    size = SudokuBoard.SIZE

    # 1. Check rows
    for r in range(size):
        for digit in range(1, 10):
            positions = [
                (r, c)
                for c in range(size)
                if (r, c) in cand_map and digit in cand_map[(r, c)]
            ]
            if len(positions) == 1:
                pr, pc = positions[0]
                return Hint(
                    row=pr,
                    col=pc,
                    value=digit,
                    strategy="Hidden Single (Row)",
                    reason=f"In row {r + 1}, digit {digit} can only be placed at ({pr + 1}, {pc + 1}).",
                )

    # 2. Check columns
    for c in range(size):
        for digit in range(1, 10):
            positions = [
                (r, c)
                for r in range(size)
                if (r, c) in cand_map and digit in cand_map[(r, c)]
            ]
            if len(positions) == 1:
                pr, pc = positions[0]
                return Hint(
                    row=pr,
                    col=pc,
                    value=digit,
                    strategy="Hidden Single (Column)",
                    reason=f"In column {c + 1}, digit {digit} can only be placed at ({pr + 1}, {pc + 1}).",
                )

    # 3. Check 3x3 boxes
    for box_r in range(0, size, 3):
        for box_c in range(0, size, 3):
            for digit in range(1, 10):
                positions = [
                    (r, c)
                    for r in range(box_r, box_r + 3)
                    for c in range(box_c, box_c + 3)
                    if (r, c) in cand_map and digit in cand_map[(r, c)]
                ]
                if len(positions) == 1:
                    pr, pc = positions[0]
                    box_num = (box_r // 3) * 3 + (box_c // 3) + 1
                    return Hint(
                        row=pr,
                        col=pc,
                        value=digit,
                        strategy="Hidden Single (Box)",
                        reason=f"In 3x3 box {box_num}, digit {digit} fits only at ({pr + 1}, {pc + 1}).",
                    )

    return None


def get_next_hint(board: SudokuBoard) -> Optional[Hint]:
    """Return the next logical hint for `board`, or None if solved/invalid/unsolvable."""
    if board.has_conflicts() or board.is_solved():
        return None

    cand_map = _all_candidate_maps(board)
    if any(len(cands) == 0 for cands in cand_map.values()):
        return None

    naked = _find_naked_single(board, cand_map)
    if naked is not None:
        return naked

    hidden = _find_hidden_single(board, cand_map)
    if hidden is not None:
        return hidden

    result = solve_csp(board)
    if not result.solved or result.board is None:
        return None

    for r, c in board.empty_cells():
        val = result.board.get(r, c)
        if val != 0 and board.is_valid_placement(r, c, val):
            return Hint(
                row=r,
                col=c,
                value=val,
                strategy="CSP Deduction",
                reason=f"CSP search determines {val} at ({r + 1}, {c + 1}) to maintain a valid solution.",
            )

    return None
