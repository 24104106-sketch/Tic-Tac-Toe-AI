"""Plain Minimax algorithm implementation.

Theoretical background:
Minimax is a decision-theoretic backtracking search algorithm used in zero-sum,
two-player, perfect-information games. The maximizer seeks the highest evaluated score,
while the minimizer seeks the lowest evaluated score.
Terminal scoring:
- Win for player: +10 - depth (wins earlier have strictly higher utility)
- Loss for player: depth - 10 (losses delayed as much as possible have higher utility)
- Draw: 0

Time Complexity: O(b^d), where b is branching factor (up to 9 in Tic-Tac-Toe) and d is depth (up to 9).
Space Complexity: O(d) for recursion stack.
"""

from __future__ import annotations

from arena.board import Board
from arena.config import DRAW_SCORE, LOSS_SCORE_BASE, PLAYER_O, PLAYER_X, WIN_SCORE_BASE


class Minimax:
    """Minimax search algorithm with node counting and optional memoization."""

    def __init__(self, use_memo: bool = False) -> None:
        """Initialize Minimax solver.

        Args:
            use_memo: If True, uses a transposition table (cache) keyed by (board.cells, player, is_maximizing).
        """
        self.use_memo = use_memo
        self.nodes_explored = 0
        self.memo: dict[tuple[tuple[str, ...], str, bool], tuple[int, int | None]] = {}

    def reset_stats(self) -> None:
        """Reset node exploration counter and memoization cache."""
        self.nodes_explored = 0
        self.memo.clear()

    def search(
        self,
        board: Board,
        player: str,
        depth_limit: int | None = None,
    ) -> tuple[int, int | None]:
        """Find the optimal move and its evaluated score for player.

        Args:
            board: Current board state.
            player: Maximizing player mark ('X' or 'O').
            depth_limit: Optional search depth cut-off.

        Returns:
            Tuple of (best_score, best_move_index).
        """
        self.reset_stats()
        return self._minimax(
            board, player, depth=0, is_maximizing=True, depth_limit=depth_limit
        )

    def evaluate_all_moves(
        self,
        board: Board,
        player: str,
        depth_limit: int | None = None,
    ) -> list[tuple[int, int]]:
        """Evaluate and return (cell, score) for every legal move.

        Args:
            board: Current board state.
            player: Player whose perspective we are evaluating.
            depth_limit: Optional search depth cut-off.

        Returns:
            List of (move, score) tuples for all legal moves.
        """
        moves = board.get_legal_moves()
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
                score, _ = self._minimax(
                    next_board,
                    player,
                    depth=1,
                    is_maximizing=False,
                    depth_limit=depth_limit,
                )
            results.append((move, score))

        # Sort descending by score
        results.sort(key=lambda x: x[1], reverse=True)
        return results

    def _minimax(
        self,
        board: Board,
        player: str,
        depth: int,
        is_maximizing: bool,
        depth_limit: int | None = None,
    ) -> tuple[int, int | None]:
        """Recursive minimax search."""
        self.nodes_explored += 1
        opponent = PLAYER_O if player == PLAYER_X else PLAYER_X

        # Check terminal state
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

        memo_key = (board.cells, player, is_maximizing)
        if self.use_memo and memo_key in self.memo:
            return self.memo[memo_key]

        legal_moves = board.get_legal_moves()
        best_move: int | None = None

        if is_maximizing:
            max_eval = -float("inf")
            for move in legal_moves:
                next_board = board.make_move(move, player)
                evaluation, _ = self._minimax(
                    next_board,
                    player,
                    depth + 1,
                    is_maximizing=False,
                    depth_limit=depth_limit,
                )
                if evaluation > max_eval:
                    max_eval = evaluation
                    best_move = move
            result = (int(max_eval), best_move)
        else:
            min_eval = float("inf")
            for move in legal_moves:
                next_board = board.make_move(move, opponent)
                evaluation, _ = self._minimax(
                    next_board,
                    player,
                    depth + 1,
                    is_maximizing=True,
                    depth_limit=depth_limit,
                )
                if evaluation < min_eval:
                    min_eval = evaluation
                    best_move = move
            result = (int(min_eval), best_move)

        if self.use_memo:
            self.memo[memo_key] = result
        return result
