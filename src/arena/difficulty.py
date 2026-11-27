"""Difficulty configuration for Minimax Arena: Easy, Medium, Hard."""

from __future__ import annotations

import random

from arena.agents import Agent, AlphaBetaAgent, GreedyAgent, MinimaxAgent, RandomAgent
from arena.board import Board
from arena.config import PLAYER_O, PLAYER_X


class DifficultyAgent(Agent):
    """Composite agent implementing Easy, Medium, and Hard difficulty levels.

    - Easy: Random moves with occasional blunders.
    - Medium: Immediately wins or blocks, otherwise depth-limited search or random.
    - Hard: Full Minimax or Alpha-Beta (unbeatable for 3x3).
    """

    def __init__(
        self,
        level: str = "hard",
        algo: str = "alphabeta",
        player: str = PLAYER_O,
        use_memo: bool = False,
        depth_limit: int | None = None,
    ) -> None:
        """Initialize difficulty agent.

        Args:
            level: 'easy', 'medium', or 'hard'.
            algo: 'minimax' or 'alphabeta'.
            player: 'X' or 'O'.
            use_memo: Whether to enable memoization for Hard.
            depth_limit: Optional depth limit.
        """
        super().__init__(f"{algo.capitalize()}_{level.capitalize()}", player)
        self.level = level.lower()
        self.algo = algo.lower()
        self.use_memo = use_memo
        self.depth_limit = depth_limit

        self._random_agent = RandomAgent(player=player)
        self._greedy_agent = GreedyAgent(player=player)

        if self.algo == "minimax":
            self._smart_agent: Agent = MinimaxAgent(
                player=player, use_memo=use_memo, depth_limit=depth_limit
            )
        else:
            self._smart_agent = AlphaBetaAgent(
                player=player, use_memo=use_memo, depth_limit=depth_limit
            )

    def select_move(self, board: Board) -> int | None:
        """Select move according to difficulty level."""
        if board.is_terminal():
            return None

        if self.level == "easy":
            # 85% random, 15% greedy (mostly random with frequent blunders)
            if random.random() < 0.15:
                move = self._greedy_agent.select_move(board)
            else:
                move = self._random_agent.select_move(board)
            self.nodes_explored = 1
            return move

        if self.level == "medium":
            # Wins or blocks immediately if possible; otherwise plays shallow search or random
            legal_moves = board.get_legal_moves()
            opponent = PLAYER_O if self.player == PLAYER_X else PLAYER_X

            # Win immediately
            for m in legal_moves:
                if board.make_move(m, self.player).get_winner() == self.player:
                    self.nodes_explored = len(legal_moves)
                    return m
            # Block immediately
            for m in legal_moves:
                if board.make_move(m, opponent).get_winner() == opponent:
                    self.nodes_explored = len(legal_moves)
                    return m

            # 60% smart move (depth 2), 40% random
            if random.random() < 0.60:
                if isinstance(self._smart_agent, AlphaBetaAgent):
                    _, smart_m = self._smart_agent.solver.search(
                        board, self.player, depth_limit=2
                    )
                    self.nodes_explored = self._smart_agent.solver.nodes_explored
                    if smart_m is not None:
                        return smart_m
                elif isinstance(self._smart_agent, MinimaxAgent):
                    _, smart_m = self._smart_agent.solver.search(
                        board, self.player, depth_limit=2
                    )
                    self.nodes_explored = self._smart_agent.solver.nodes_explored
                    if smart_m is not None:
                        return smart_m
            self.nodes_explored = 1
            return random.choice(legal_moves)

        # Hard: Full unbeatable search
        move = self._smart_agent.select_move(board)
        self.nodes_explored = self._smart_agent.nodes_explored
        return move
