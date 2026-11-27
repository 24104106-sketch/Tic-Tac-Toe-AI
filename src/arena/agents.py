"""Agent interfaces and implementations: Random, Greedy, Minimax, AlphaBeta, Human."""

from __future__ import annotations

import abc
import random

from arena.alphabeta import AlphaBeta
from arena.board import Board
from arena.config import DEFAULT_4X4_DEPTH_LIMIT, PLAYER_O, PLAYER_X
from arena.minimax import Minimax


class Agent(abc.ABC):
    """Abstract base class for all game players/agents."""

    def __init__(self, name: str, player: str) -> None:
        """Initialize agent.

        Args:
            name: Readable name of agent.
            player: Mark assigned to agent ('X' or 'O').
        """
        self.name = name
        self.player = player
        self.nodes_explored = 0
        self.time_taken = 0.0

    @abc.abstractmethod
    def select_move(self, board: Board) -> int | None:
        """Select a legal cell index on the given board.

        Args:
            board: Current board state.

        Returns:
            Cell index chosen, or None if no legal moves exist.
        """
        pass


class HumanAgent(Agent):
    """Placeholder human agent for player tracking."""

    def select_move(self, board: Board) -> int | None:
        """Human moves are provided via UI/CLI input."""
        return None


class RandomAgent(Agent):
    """Agent that chooses uniformly at random among legal moves."""

    def __init__(self, name: str = "Random", player: str = PLAYER_O) -> None:
        super().__init__(name, player)

    def select_move(self, board: Board) -> int | None:
        moves = board.get_legal_moves()
        self.nodes_explored = 1
        return random.choice(moves) if moves else None


class GreedyAgent(Agent):
    """Agent that takes immediate winning moves or blocks immediate opponent wins."""

    def __init__(self, name: str = "Greedy", player: str = PLAYER_O) -> None:
        super().__init__(name, player)

    def select_move(self, board: Board) -> int | None:
        legal_moves = board.get_legal_moves()
        if not legal_moves:
            return None

        self.nodes_explored = len(legal_moves)
        opponent = PLAYER_O if self.player == PLAYER_X else PLAYER_X

        # 1. Check if can win immediately
        for move in legal_moves:
            next_b = board.make_move(move, self.player)
            if next_b.get_winner() == self.player:
                return move

        # 2. Check if must block opponent immediate win
        for move in legal_moves:
            next_b = board.make_move(move, opponent)
            if next_b.get_winner() == opponent:
                return move

        # 3. Otherwise random move
        return random.choice(legal_moves)


class MinimaxAgent(Agent):
    """Agent using plain Minimax search."""

    def __init__(
        self,
        name: str = "Minimax",
        player: str = PLAYER_O,
        use_memo: bool = False,
        depth_limit: int | None = None,
    ) -> None:
        super().__init__(name, player)
        self.solver = Minimax(use_memo=use_memo)
        self.depth_limit = depth_limit

    def select_move(self, board: Board) -> int | None:
        if board.is_terminal():
            return None
        depth = self.depth_limit
        if board.size > 3 and depth is None:
            depth = DEFAULT_4X4_DEPTH_LIMIT

        _, best_move = self.solver.search(board, self.player, depth_limit=depth)
        self.nodes_explored = self.solver.nodes_explored
        return best_move


class AlphaBetaAgent(Agent):
    """Agent using Minimax with Alpha-Beta Pruning and move ordering."""

    def __init__(
        self,
        name: str = "AlphaBeta",
        player: str = PLAYER_O,
        use_memo: bool = False,
        move_ordering: bool = True,
        depth_limit: int | None = None,
    ) -> None:
        super().__init__(name, player)
        self.solver = AlphaBeta(use_memo=use_memo, move_ordering=move_ordering)
        self.depth_limit = depth_limit

    def select_move(self, board: Board) -> int | None:
        if board.is_terminal():
            return None
        depth = self.depth_limit
        if board.size > 3 and depth is None:
            depth = DEFAULT_4X4_DEPTH_LIMIT

        _, best_move = self.solver.search(board, self.player, depth_limit=depth)
        self.nodes_explored = self.solver.nodes_explored
        return best_move
