import json
from pathlib import Path
from typing import List, Optional, Set, Tuple

Grid = List[List[int]]
Coord = Tuple[int, int]


class SudokuBoard:
    """Represents a 9x9 Sudoku board with validation, helpers, and puzzle loading."""

    SIZE = 9
    BOX_SIZE = 3
    DIGITS = set(range(1, 10))

    def __init__(self, grid: Grid) -> None:
        self._validate_shape(grid)
        self.grid: Grid = [[int(cell) for cell in row] for row in grid]

    @classmethod
    def _validate_shape(cls, grid: Grid) -> None:
        if not isinstance(grid, list) or len(grid) != cls.SIZE:
            raise ValueError("Board must be a 9x9 list of lists.")
        for row in grid:
            if not isinstance(row, list) or len(row) != cls.SIZE:
                raise ValueError("Each row in the Sudoku board must have length 9.")
            for val in row:
                if not isinstance(val, int) or isinstance(val, bool) or not (0 <= val <= 9):
                    raise ValueError(f"Invalid cell value {val!r}; expected integer from 0 to 9.")

    def clone(self) -> "SudokuBoard":
        """Return a deep copy of this SudokuBoard."""
        return SudokuBoard(self.grid)

    def copy_grid(self) -> Grid:
        """Return a fresh 9x9 list copy of the underlying grid."""
        return [row[:] for row in self.grid]

    def get(self, row: int, col: int) -> int:
        return self.grid[row][col]

    def set(self, row: int, col: int, value: int) -> None:
        if not (0 <= value <= 9):
            raise ValueError(f"Value {value} out of range (0..9).")
        self.grid[row][col] = value

    def clear(self, row: int, col: int) -> None:
        self.grid[row][col] = 0

    def is_empty(self, row: int, col: int) -> bool:
        return self.grid[row][col] == 0

    def find_empty(self) -> Optional[Coord]:
        """Return the first (row, col) with value 0 in row-major order, or None if full."""
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                if self.grid[r][c] == 0:
                    return (r, c)
        return None

    def empty_cells(self) -> List[Coord]:
        """Return all (row, col) coordinates currently holding 0."""
        return [
            (r, c)
            for r in range(self.SIZE)
            for c in range(self.SIZE)
            if self.grid[r][c] == 0
        ]

    @staticmethod
    def box_coords(row: int, col: int) -> Tuple[int, int, int, int]:
        """Return (start_row, end_row, start_col, end_col) for the 3x3 box containing (row, col)."""
        box_r = (row // 3) * 3
        box_c = (col // 3) * 3
        return box_r, box_r + 3, box_c, box_c + 3

    def peer_values(self, row: int, col: int) -> Set[int]:
        """Return non-zero values in the same row, column, and 3x3 box (excluding self)."""
        seen: Set[int] = set()

        for c in range(self.SIZE):
            if c != col and self.grid[row][c] != 0:
                seen.add(self.grid[row][c])

        for r in range(self.SIZE):
            if r != row and self.grid[r][col] != 0:
                seen.add(self.grid[r][col])

        r0, r1, c0, c1 = self.box_coords(row, col)
        for r in range(r0, r1):
            for c in range(c0, c1):
                if (r, c) != (row, col) and self.grid[r][c] != 0:
                    seen.add(self.grid[r][c])

        return seen

    def candidates(self, row: int, col: int) -> List[int]:
        """Return sorted valid digits (1..9) that can be placed at an empty (row, col)."""
        if not self.is_empty(row, col):
            return []
        used = self.peer_values(row, col)
        return [d for d in range(1, 10) if d not in used]

    def is_valid_placement(self, row: int, col: int, value: int) -> bool:
        """Check whether placing `value` (1..9) at (row, col) does not violate row/col/box rules."""
        if value not in self.DIGITS:
            return False
        return value not in self.peer_values(row, col)

    def has_conflicts(self) -> bool:
        """Return True if any non-zero cell duplicates another non-zero cell in its row, col, or box."""
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                val = self.grid[r][c]
                if val != 0 and val in self.peer_values(r, c):
                    return True
        return False

    def is_solved(self) -> bool:
        """Return True iff the board has no zeros and has no rule conflicts."""
        if self.has_conflicts():
            return False
        return all(self.grid[r][c] in self.DIGITS for r in range(self.SIZE) for c in range(self.SIZE))

    def format_grid(self) -> str:
        """Return a readable ASCII representation of the 9x9 Sudoku board."""
        lines: List[str] = []
        for r in range(self.SIZE):
            if r > 0 and r % 3 == 0:
                lines.append("-" * 21)
            row_items: List[str] = []
            for c in range(self.SIZE):
                if c > 0 and c % 3 == 0:
                    row_items.append("|")
                val = self.grid[r][c]
                row_items.append("." if val == 0 else str(val))
            lines.append(" ".join(row_items))
        return "\n".join(lines)

    @staticmethod
    def load_puzzles(filepath: str | Path = "data/puzzles.json") -> List[dict]:
        """Load puzzle records from a JSON file."""
        path = Path(filepath)
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("puzzles.json must contain a list of puzzle objects.")
        return data

    @classmethod
    def from_puzzle_id(cls, puzzle_id: str, filepath: str | Path = "data/puzzles.json") -> "SudokuBoard":
        """Load a specific puzzle by `id` from `puzzles.json`."""
        for item in cls.load_puzzles(filepath):
            if item.get("id") == puzzle_id:
                return cls(item["board"])
        raise KeyError(f"Puzzle id {puzzle_id!r} not found in {filepath}.")
