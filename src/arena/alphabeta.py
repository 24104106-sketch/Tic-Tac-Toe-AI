"""Alpha-Beta Pruning minimax search algorithm.

Theoretical background:
Alpha-Beta pruning optimizes Minimax search by eliminating subtrees that cannot
influence the final decision:
- Alpha is the best (highest-value) choice found so far along any choice point on the path for Maximizer.
- Beta is the best (lowest-value) choice found so far along any choice point on the path for Minimizer.
When beta <= alpha, the opponent already has a better move elsewhere, so this branch is pruned.

Move ordering:
Exploring the best moves first maximizes pruning efficiency:
- Worst-case time complexity (random move ordering): O(b^d).
- Best-case time complexity (optimal move ordering): O(b^(d/2)), doubling effective search depth.
In Tic-Tac-Toe, move ordering prioritizes: Center -> Corners -> Edges.
"""

from __future__ import annotations

from arena.board import Board
from arena.config import DRAW_SCORE, LOSS_SCORE_BASE, PLAYER_O, PLAYER_X, WIN_SCORE_BASE


def get_ordered_moves(board: Board) -> list[int]:
    """Return legal moves ordered by strategic priority: center, corners, edges.

    Args:
        board: Board instance.

    Returns:
        List of legal cell indices ordered for maximum pruning.
    """
    legal = set(board.get_legal_moves())
    size = board.size
    ordered: list[int] = []

    # Centers
    if size % 2 == 1:
        c = size // 2
        centers = [c * size + c]
    else:
        c1, c2 = size // 2 - 1, size // 2
        centers = [
            c1 * size + c1,
            c1 * size + c2,
            c2 * size + c1,
            c2 * size + c2,
        ]

    for cell in centers:
        if cell in legal:
            ordered.append(cell)
            legal.remove(cell)

    # Corners
    corners = [
        0,
        size - 1,
        (size - 1) * size,
        (size - 1) * size + (size - 1),
    ]
    for cell in corners:
        if cell in legal:
            ordered.append(cell)
            legal.remove(cell)

    # Remaining (edges / inner cells)
    for cell in range(board.total_cells):
        if cell in legal:
            ordered.append(cell)

    return ordered


class AlphaBeta:
    """Minimax with Alpha-Beta Pruning, move ordering, and node counting."""

    def __init__(self, use_memo: bool = False, move_ordering: bool = True) -> None:
        """Initialize AlphaBeta solver.

        Args:
            use_memo: If True, uses a transposition table.
            move_ordering: If True, uses strategic move ordering (center -> corners -> edges).
        """
        self.use_memo = use_memo
        self.move_ordering = move_ordering
        self.nodes_explored = 0
        self.prune_count = 0
        self.memo: dict[
            tuple[tuple[str, ...], str, bool, float, float], tuple[int, int | None]
        ] = {}

    def reset_stats(self) -> None:
        """Reset exploration counters and cache."""
        self.nodes_explored = 0
        self.prune_count = 0
        self.memo.clear()

    def search(
        self,
        board: Board,
        player: str,
        depth_limit: int | None = None,
    ) -> tuple[int, int | None]:
        """Find best move and its evaluated score using Alpha-Beta pruning."""
        self.reset_stats()
        return self._alphabeta(
            board,
            player,
            depth=0,
            alpha=-float("inf"),
            beta=float("inf"),
            is_maximizing=True,
            depth_limit=depth_limit,
        )

    def evaluate_all_moves(
        self,
        board: Board,
        player: str,
        depth_limit: int | None = None,
    ) -> list[tuple[int, int]]:
        """Evaluate every legal move, returning (cell, score) for game-tree analysis."""
        moves = (
            get_ordered_moves(board) if self.move_ordering else board.get_legal_moves()
        )
        results: list[tuple[int, int]] = []
        opponent = PLAYER_O if player == PLAYER_X else PLAYER_X

        for move in moves:
            next_board = board.make_move(move, player)
            self.nodes_explored += 1
            if next_board.is_terminal():
                winner = next_board.get_winner()
                if winner == player:
                    score = WIN_SCORE_BASE - 1
                elif winner == opponent:
                    score = 1 + LOSS_SCORE_BASE
                else:
                    score = DRAW_SCORE
            else:
                score, _ = self._alphabeta(
                    next_board,
                    player,
                    depth=1,
                    alpha=-float("inf"),
                    beta=float("inf"),
                    is_maximizing=False,
                    depth_limit=depth_limit,
                )
            results.append((move, score))

        results.sort(key=lambda x: x[1], reverse=True)
        return results

    def _alphabeta(
        self,
        board: Board,
        player: str,
        depth: int,
        alpha: float,
        beta: float,
        is_maximizing: bool,
        depth_limit: int | None = None,
    ) -> tuple[int, int | None]:
        """Recursive alpha-beta search."""
        self.nodes_explored += 1
        opponent = PLAYER_O if player == PLAYER_X else PLAYER_X

        # Terminal tests
        winner = board.get_winner()
        if winner == player:
            return WIN_SCORE_BASE - depth, None
        if winner == opponent:
            return depth + LOSS_SCORE_BASE, None
        if board.is_draw():
            return DRAW_SCORE, None

        if depth_limit is not None and depth >= depth_limit:
            from arena.heuristics import evaluate_board

            return evaluate_board(board, player), None

        memo_key = (board.cells, player, is_maximizing, alpha, beta)
        if self.use_memo and memo_key in self.memo:
            return self.memo[memo_key]

        moves = (
            get_ordered_moves(board) if self.move_ordering else board.get_legal_moves()
        )
        best_move: int | None = None

        if is_maximizing:
            max_eval = -float("inf")
            for move in moves:
                next_board = board.make_move(move, player)
                evaluation, _ = self._alphabeta(
                    next_board,
                    player,
                    depth + 1,
                    alpha,
                    beta,
                    is_maximizing=False,
                    depth_limit=depth_limit,
                )
                if evaluation > max_eval:
                    max_eval = evaluation
                    best_move = move
                alpha = max(alpha, evaluation)
                if beta <= alpha:
                    self.prune_count += 1
                    break  # Beta cut-off
            result = (int(max_eval), best_move)
        else:
            min_eval = float("inf")
            for move in moves:
                next_board = board.make_move(move, opponent)
                evaluation, _ = self._alphabeta(
                    next_board,
                    player,
                    depth + 1,
                    alpha,
                    beta,
                    is_maximizing=True,
                    depth_limit=depth_limit,
                )
                if evaluation < min_eval:
                    min_eval = evaluation
                    best_move = move
                beta = min(beta, evaluation)
                if beta <= alpha:
                    self.prune_count += 1
                    break  # Alpha cut-off
            result = (int(min_eval), best_move)

        if self.use_memo:
            self.memo[memo_key] = result
        return result
