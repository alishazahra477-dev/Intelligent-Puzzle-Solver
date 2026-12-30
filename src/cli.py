import argparse
from typing import Optional

from src.baseline import solve_backtracking
from src.board import SudokuBoard
from src.csp_solver import solve_csp
from src.hints import get_next_hint


def _cmd_list(puzzles_path: str) -> int:
    puzzles = SudokuBoard.load_puzzles(puzzles_path)
    for item in puzzles:
        print(f"{item['id']} | difficulty={item.get('difficulty')} | solvable={item.get('solvable')}")
    return 0


def _cmd_solve(puzzle_id: str, solver: str, puzzles_path: str) -> int:
    board = SudokuBoard.from_puzzle_id(puzzle_id, puzzles_path)
    print("Initial Board:")
    print(board.format_grid())
    print()

    if solver == "baseline":
        stats = solve_backtracking(board)
        label = "Baseline Backtracking"
    elif solver == "csp":
        stats = solve_csp(board)
        label = "CSP (MRV + Forward Checking)"
    else:
        raise ValueError(f"Unknown solver: {solver}")

    print(f"Solver: {label}")
    print(f"Solved: {stats.solved} | Steps: {stats.steps} | Backtracks: {stats.backtracks} | Time: {stats.elapsed_ms:.3f} ms")
    if stats.board is not None:
        print("\nResult Board:")
        print(stats.board.format_grid())
    return 0 if stats.solved else 1


def _cmd_compare(puzzle_id: str, puzzles_path: str) -> int:
    board = SudokuBoard.from_puzzle_id(puzzle_id, puzzles_path)
    base = solve_backtracking(board)
    csp = solve_csp(board)

    print(f"Comparison for '{puzzle_id}':")
    print(f"  Baseline -> solved={base.solved}, steps={base.steps}, backtracks={base.backtracks}, time={base.elapsed_ms:.3f} ms")
    print(f"  CSP      -> solved={csp.solved}, steps={csp.steps}, backtracks={csp.backtracks}, time={csp.elapsed_ms:.3f} ms")
    return 0


def _cmd_hint(puzzle_id: str, puzzles_path: str) -> int:
    board = SudokuBoard.from_puzzle_id(puzzle_id, puzzles_path)
    hint = get_next_hint(board)
    if hint is None:
        print(f"No hint available for '{puzzle_id}' (solved, conflicting, or unsolvable).")
        return 1
    print(f"Hint for '{puzzle_id}': Row {hint.row + 1}, Col {hint.col + 1} -> {hint.value}")
    print(f"Strategy: {hint.strategy}")
    print(f"Reason: {hint.reason}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Intelligent Puzzle Solver CLI")
    parser.add_argument("--data", default="data/puzzles.json", help="Path to puzzles JSON file")

    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("list", help="List available puzzles")

    solve_p = subparsers.add_parser("solve", help="Solve a puzzle")
    solve_p.add_argument("puzzle_id", help="Puzzle ID from JSON")
    solve_p.add_argument("--solver", choices=["baseline", "csp"], default="csp", help="Solver algorithm")

    cmp_p = subparsers.add_parser("compare", help="Compare baseline vs CSP solver on a puzzle")
    cmp_p.add_argument("puzzle_id", help="Puzzle ID from JSON")

    hint_p = subparsers.add_parser("hint", help="Get next logical hint for a puzzle")
    hint_p.add_argument("puzzle_id", help="Puzzle ID from JSON")

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "list":
        return _cmd_list(args.data)
    if args.command == "solve":
        return _cmd_solve(args.puzzle_id, args.solver, args.data)
    if args.command == "compare":
        return _cmd_compare(args.puzzle_id, args.data)
    if args.command == "hint":
        return _cmd_hint(args.puzzle_id, args.data)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
