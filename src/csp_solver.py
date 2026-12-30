import time
from typing import Dict, List, Optional, Tuple

from src.baseline import SearchStats
from src.board import Coord, SudokuBoard


def _peers_of(row: int, col: int) -> List[Coord]:
    """Return all distinct cell coordinates sharing a row, column, or 3x3 box with (row, col)."""
    peers = set()

    for c in range(SudokuBoard.SIZE):
        if c != col:
            peers.add((row, c))

    for r in range(SudokuBoard.SIZE):
        if r != row:
            peers.add((r, col))

    r0, r1, c0, c1 = SudokuBoard.box_coords(row, col)
    for r in range(r0, r1):
        for c in range(c0, c1):
            if (r, c) != (row, col):
                peers.add((r, c))

    return list(peers)


PEER_MAP: Dict[Coord, List[Coord]] = {
    (r, c): _peers_of(r, c)
    for r in range(SudokuBoard.SIZE)
    for c in range(SudokuBoard.SIZE)
}


def solve_csp(board: SudokuBoard) -> SearchStats:
    """Solve a SudokuBoard using backtracking with MRV variable ordering and forward checking."""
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

    domains: Dict[Coord, List[int]] = {}
    for cell in working.empty_cells():
        cands = working.candidates(cell[0], cell[1])
        if not cands:
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            return SearchStats(
                solved=False,
                steps=steps,
                backtracks=backtracks,
                elapsed_ms=elapsed_ms,
                board=working,
            )
        domains[cell] = cands

    def _select_mrv_var(current_domains: Dict[Coord, List[int]]) -> Coord:
        """Select unassigned cell with Minimum Remaining Values (tie-break by row, col)."""
        return min(current_domains.keys(), key=lambda pos: (len(current_domains[pos]), pos[0], pos[1]))

    def _forward_check(
        assigned_cell: Coord,
        assigned_val: int,
        current_domains: Dict[Coord, List[int]],
    ) -> Optional[Dict[Coord, List[int]]]:
        """Prune `assigned_val` from unassigned peers' domains; return None on wipeout."""
        updated: Dict[Coord, List[int]] = {}
        for pos, dom in current_domains.items():
            if pos == assigned_cell:
                continue
            updated[pos] = dom[:]

        for peer in PEER_MAP[assigned_cell]:
            if peer in updated and assigned_val in updated[peer]:
                pruned = [v for v in updated[peer] if v != assigned_val]
                if not pruned:
                    return None
                updated[peer] = pruned

        return updated

    def _search(current_domains: Dict[Coord, List[int]]) -> bool:
        nonlocal steps, backtracks

        if not current_domains:
            return True

        cell = _select_mrv_var(current_domains)
        row, col = cell

        for val in current_domains[cell]:
            steps += 1
            if not working.is_valid_placement(row, col, val):
                continue

            next_domains = _forward_check(cell, val, current_domains)
            if next_domains is None:
                backtracks += 1
                continue

            working.set(row, col, val)
            if _search(next_domains):
                return True

            working.clear(row, col)
            backtracks += 1

        return False

    is_solved = _search(domains)
    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    return SearchStats(
        solved=is_solved,
        steps=steps,
        backtracks=backtracks,
        elapsed_ms=elapsed_ms,
        board=working,
    )
