"""Game controller for Tic-Tac-Toe.

Manages turns, move history, undo operations, score tracking, and terminal state checks.
Strictly decoupled from all I/O operations for 100% unit-testability.
"""

from __future__ import annotations

from arena.board import Board
from arena.config import DEFAULT_BOARD_SIZE, PLAYER_O, PLAYER_X


class Game:
    """Tic-Tac-Toe game session controller."""

    def __init__(
        self,
        size: int = DEFAULT_BOARD_SIZE,
        starting_player: str = PLAYER_X,
    ) -> None:
        """Initialize game session.

        Args:
            size: Dimension of board (3 or 4).
            starting_player: Player to move first ('X' or 'O').
        """
        if starting_player not in (PLAYER_X, PLAYER_O):
            raise ValueError(f"Invalid starting player: {starting_player}")
        self.size = size
        self.starting_player = starting_player
        self.current_player = starting_player
        self.board = Board(size=size)
        self.history: list[tuple[Board, int, str]] = []  # (prev_board, move, player)
        self.winner: str | None = None
        self.winning_line: tuple[int, ...] | None = None
        self.is_over: bool = False

    def play_move(self, cell: int) -> bool:
        """Play a move for the current player.

        Args:
            cell: Cell index (0 to size*size - 1).

        Returns:
            True if move was valid and played, False otherwise.
        """
        if self.is_over:
            return False
        if not self.board.is_valid_cell(cell) or not self.board.is_empty(cell):
            return False

        # Record history
        prev_board = self.board
        player = self.current_player
        self.board = self.board.make_move(cell, player)
        self.history.append((prev_board, cell, player))

        # Check terminal state
        win = self.board.check_winner()
        if win is not None:
            self.winner = win[0]
            self.winning_line = win[1]
            self.is_over = True
        elif self.board.is_draw():
            self.winner = None
            self.winning_line = None
            self.is_over = True
        else:
            self.current_player = (
                PLAYER_O if self.current_player == PLAYER_X else PLAYER_X
            )

        return True

    def undo(self, steps: int = 1) -> int:
        """Undo the specified number of moves.

        Args:
            steps: Number of moves to step backward (e.g., 2 to undo human + AI pair).

        Returns:
            Number of steps actually undone.
        """
        undone = 0
        while steps > 0 and self.history:
            prev_board, _, _ = self.history.pop()
            self.board = prev_board
            undone += 1
            steps -= 1

        if undone > 0:
            # Recompute game state from the restored board
            self.is_over = False
            self.winner = None
            self.winning_line = None
            # Current player is the starting player alternated by number of moves played
            num_moves = len(self.history)
            if num_moves % 2 == 0:
                self.current_player = self.starting_player
            else:
                self.current_player = (
                    PLAYER_O if self.starting_player == PLAYER_X else PLAYER_X
                )

        return undone

    def reset(self) -> None:
        """Reset the game to initial state."""
        self.board = Board(size=self.size)
        self.current_player = self.starting_player
        self.history.clear()
        self.winner = None
        self.winning_line = None
        self.is_over = False

    def get_move_history(self) -> list[tuple[int, str]]:
        """Return list of (cell, player) tuples representing played moves."""
        return [(move, player) for _, move, player in self.history]

    def to_dict(self) -> dict:
        """Export game state to serializable dictionary for web API/JSON."""
        return {
            "size": self.size,
            "starting_player": self.starting_player,
            "current_player": self.current_player,
            "cells": list(self.board.cells),
            "is_over": self.is_over,
            "winner": self.winner,
            "winning_line": list(self.winning_line) if self.winning_line else None,
            "history": self.get_move_history(),
            "legal_moves": self.board.get_legal_moves(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> Game:
        """Reconstruct a Game instance from serialized state dictionary."""
        game = cls(
            size=data.get("size", DEFAULT_BOARD_SIZE),
            starting_player=data.get("starting_player", PLAYER_X),
        )
        game.board = Board(size=game.size, cells=tuple(data.get("cells", [])))
        game.current_player = data.get("current_player", game.starting_player)
        game.is_over = data.get("is_over", False)
        game.winner = data.get("winner")
        win_line = data.get("winning_line")
        game.winning_line = tuple(win_line) if win_line else None
        # Reconstruct history if present
        hist_data = data.get("history", [])
        if hist_data:
            # We construct history boards from moves
            replay_board = Board(size=game.size)
            game.history = []
            for cell, player in hist_data:
                game.history.append((replay_board, cell, player))
                replay_board = replay_board.make_move(cell, player)
        return game
