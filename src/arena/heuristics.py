"""Evaluation functions and heuristics for N x N boards.

Used for 4x4 boards or depth-limited search where full exploration is impractical.
"""

from __future__ import annotations

from arena.board import Board
from arena.config import EMPTY, PLAYER_O, PLAYER_X


def evaluate_board(board: Board, player: str) -> int:
    """Evaluate board state heuristically for depth-limited search.

    Args:
        board: The Board instance.
        player: The player from whose perspective to evaluate (PLAYER_X or PLAYER_O).

    Returns:
        Heuristic score: positive if favorable to player, negative if favorable to opponent.
    """
    opponent = PLAYER_O if player == PLAYER_X else PLAYER_X

    # Check terminal win first
    winner = board.get_winner()
    if winner == player:
        return 1000
    if winner == opponent:
        return -1000
    if board.is_draw():
        return 0

    score = 0
    size = board.size

    for line in board.winning_lines:
        p_count = sum(1 for idx in line if board.cells[idx] == player)
        o_count = sum(1 for idx in line if board.cells[idx] == opponent)
        empty_count = sum(1 for idx in line if board.cells[idx] == EMPTY)

        # If only player pieces and empty
        if p_count > 0 and o_count == 0:
            if p_count == size - 1 and empty_count == 1:
                score += 50  # immediate threat
            elif p_count == size - 2 and empty_count == 2:
                score += 10
            else:
                score += p_count

        # If only opponent pieces and empty
        elif o_count > 0 and p_count == 0:
            if o_count == size - 1 and empty_count == 1:
                score -= 50  # block opponent threat
            elif o_count == size - 2 and empty_count == 2:
                score -= 10
            else:
                score -= o_count

    # Positional bias: center cells are stronger
    center_indices = _get_center_indices(size)
    for idx in center_indices:
        if board.cells[idx] == player:
            score += 3
        elif board.cells[idx] == opponent:
            score -= 3

    return score


def _get_center_indices(size: int) -> tuple[int, ...]:
    """Get cell indices closest to the center."""
    if size % 2 == 1:
        # Center cell for odd size
        c = size // 2
        return (c * size + c,)
    else:
        # 4 center cells for even size (e.g. 4x4)
        c1 = size // 2 - 1
        c2 = size // 2
        return (
            c1 * size + c1,
            c1 * size + c2,
            c2 * size + c1,
            c2 * size + c2,
        )
