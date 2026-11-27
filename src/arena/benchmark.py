"""Benchmark suite comparing Minimax vs Alpha-Beta Pruning.

Compares nodes explored, execution time (ms), and pruning percentage across
empty boards and representative mid-game positions.
"""

from __future__ import annotations

import time
from typing import Any

from arena.alphabeta import AlphaBeta
from arena.board import Board
from arena.config import PLAYER_O, PLAYER_X
from arena.minimax import Minimax


def run_benchmark_position(
    board: Board, player: str = PLAYER_X, name: str = "Custom Position"
) -> dict[str, Any]:
    """Benchmark Minimax vs Alpha-Beta on a single board position.

    Args:
        board: Board state to benchmark.
        player: Mover mark ('X' or 'O').
        name: Descriptive label for the test position.

    Returns:
        Dictionary comparing minimax and alphabeta performance metrics.
    """
    # Plain Minimax
    mm = Minimax(use_memo=False)
    t0 = time.perf_counter()
    mm_score, mm_move = mm.search(board, player)
    t1 = time.perf_counter()
    mm_time_ms = (t1 - t0) * 1000.0
    mm_nodes = mm.nodes_explored

    # Alpha-Beta with move ordering
    ab = AlphaBeta(use_memo=False, move_ordering=True)
    t2 = time.perf_counter()
    ab_score, ab_move = ab.search(board, player)
    t3 = time.perf_counter()
    ab_time_ms = (t3 - t2) * 1000.0
    ab_nodes = ab.nodes_explored

    # Alpha-Beta with memoization
    ab_memo = AlphaBeta(use_memo=True, move_ordering=True)
    t4 = time.perf_counter()
    ab_memo_score, ab_memo_move = ab_memo.search(board, player)
    t5 = time.perf_counter()
    ab_memo_time_ms = (t5 - t4) * 1000.0
    ab_memo_nodes = ab_memo.nodes_explored

    # Minimax with memoization
    mm_memo = Minimax(use_memo=True)
    t6 = time.perf_counter()
    mm_memo_score, mm_memo_move = mm_memo.search(board, player)
    t7 = time.perf_counter()
    mm_memo_time_ms = (t7 - t6) * 1000.0
    mm_memo_nodes = mm_memo.nodes_explored

    pruning_pct = ((mm_nodes - ab_nodes) / mm_nodes) * 100.0 if mm_nodes > 0 else 0.0

    return {
        "name": name,
        "score_equivalence": (mm_score == ab_score == ab_memo_score == mm_memo_score),
        "score": mm_score,
        "minimax": {
            "nodes": mm_nodes,
            "time_ms": round(mm_time_ms, 3),
            "move": mm_move,
        },
        "minimax_memo": {
            "nodes": mm_memo_nodes,
            "time_ms": round(mm_memo_time_ms, 3),
            "move": mm_memo_move,
        },
        "alphabeta": {
            "nodes": ab_nodes,
            "time_ms": round(ab_time_ms, 3),
            "move": ab_move,
            "pruning_pct": round(pruning_pct, 2),
        },
        "alphabeta_memo": {
            "nodes": ab_memo_nodes,
            "time_ms": round(ab_memo_time_ms, 3),
            "move": ab_memo_move,
        },
    }


def run_standard_benchmarks() -> list[dict[str, Any]]:
    """Run benchmark on empty board and varied mid-game positions."""
    results: list[dict[str, Any]] = []

    # 1. Empty 3x3 Board
    empty_b = Board(size=3)
    results.append(
        run_benchmark_position(empty_b, player=PLAYER_X, name="Empty Board (9 empty)")
    )

    # 2. 1-move in (Corner taken by X)
    b_one = Board(size=3, cells=("X", " ", " ", " ", " ", " ", " ", " ", " "))
    results.append(
        run_benchmark_position(b_one, player=PLAYER_O, name="1 Move Played (8 empty)")
    )

    # 3. 2-moves in (X corner, O center)
    b_two = Board(size=3, cells=("X", " ", " ", " ", "O", " ", " ", " ", " "))
    results.append(
        run_benchmark_position(b_two, player=PLAYER_X, name="2 Moves Played (7 empty)")
    )

    # 4. Mid-game (4 moves played)
    b_mid = Board(size=3, cells=("X", "O", " ", " ", "X", " ", " ", " ", "O"))
    results.append(
        run_benchmark_position(b_mid, player=PLAYER_X, name="Mid-game (5 empty)")
    )

    # 5. Late-game (6 moves played)
    b_late = Board(size=3, cells=("X", "O", "X", "O", "X", "O", " ", " ", " "))
    results.append(
        run_benchmark_position(b_late, player=PLAYER_X, name="Late-game (3 empty)")
    )

    return results


def format_benchmark_table(results: list[dict[str, Any]]) -> str:
    """Format benchmark results into a readable text table."""
    header = (
        f"{'Position':<26} | {'Minimax Nodes':<13} | {'AlphaBeta Nodes':<15} | "
        f"{'Pruned %':<10} | {'MM Time (ms)':<12} | {'AB Time (ms)':<12}"
    )
    separator = "-" * len(header)
    lines = [separator, header, separator]

    for r in results:
        pos = r["name"]
        mm_n = r["minimax"]["nodes"]
        ab_n = r["alphabeta"]["nodes"]
        pct = f"{r['alphabeta']['pruning_pct']}%"
        mm_t = f"{r['minimax']['time_ms']:.2f}"
        ab_t = f"{r['alphabeta']['time_ms']:.2f}"
        lines.append(
            f"{pos:<26} | {mm_n:<13} | {ab_n:<15} | {pct:<10} | {mm_t:<12} | {ab_t:<12}"
        )

    lines.append(separator)
    return "\n".join(lines)
