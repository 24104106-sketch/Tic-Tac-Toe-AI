"""Board representation and validation for N x N Tic-Tac-Toe.

This module provides an immutable board state representation or safe copy mechanisms,
win/draw checking, and legal move generation.
"""

from __future__ import annotations

from arena.config import DEFAULT_BOARD_SIZE, EMPTY, PLAYER_O, PLAYER_X


class Board:
    """Represents an N x N Tic-Tac-Toe board.

    The board cells are indexed 0 to (size * size - 1).
    Board state is stored as a tuple of strings for immutability and easy hashing/caching.
    """

    def __init__(
        self,
        size: int = DEFAULT_BOARD_SIZE,
        cells: tuple[str, ...] | None = None,
    ) -> None:
        """Initialize the board.

        Args:
            size: Dimension of the grid (default 3 for 3x3).
            cells: Optional initial tuple of cell values.
        """
        if size < 3:
            raise ValueError("Board size must be at least 3.")
        self.size = size
        self.total_cells = size * size
        if cells is None:
            self.cells: tuple[str, ...] = (EMPTY,) * self.total_cells
        else:
            if len(cells) != self.total_cells:
                raise ValueError(f"Expected {self.total_cells} cells, got {len(cells)}")
            self.cells = tuple(cells)

        self._winning_lines: tuple[tuple[int, ...], ...] = self._compute_winning_lines()

    def _compute_winning_lines(self) -> tuple[tuple[int, ...], ...]:
        """Precompute all rows, columns, and diagonal index tuples."""
        lines: list[tuple[int, ...]] = []
        n = self.size

        # Rows
        for r in range(n):
            lines.append(tuple(r * n + c for c in range(n)))

        # Columns
        for c in range(n):
            lines.append(tuple(r * n + c for r in range(n)))

        # Main diagonal (\)
        lines.append(tuple(i * n + i for i in range(n)))

        # Anti-diagonal (/)
        lines.append(tuple(i * n + (n - 1 - i) for i in range(n)))

        return tuple(lines)

    @property
    def winning_lines(self) -> tuple[tuple[int, ...], ...]:
        """Return precomputed winning lines for this board size."""
        return self._winning_lines

    def is_valid_cell(self, cell: int) -> bool:
        """Check if cell index is in valid range [0, total_cells - 1]."""
        return 0 <= cell < self.total_cells

    def is_empty(self, cell: int) -> bool:
        """Check if specified cell is empty."""
        return self.is_valid_cell(cell) and self.cells[cell] == EMPTY

    def get_legal_moves(self) -> list[int]:
        """Return list of available (empty) cell indices."""
        return [i for i, val in enumerate(self.cells) if val == EMPTY]

    def make_move(self, cell: int, player: str) -> Board:
        """Return a new Board instance with the given move applied.

        Args:
            cell: The index of the cell (0 to total_cells - 1).
            player: Mark to place ('X' or 'O').

        Raises:
            ValueError: If move is out of bounds or cell is already occupied.
        """
        if not self.is_valid_cell(cell):
            raise ValueError(
                f"Cell {cell} is out of bounds [0, {self.total_cells - 1}]."
            )
        if self.cells[cell] != EMPTY:
            raise ValueError(f"Cell {cell} is already occupied.")
        if player not in (PLAYER_X, PLAYER_O):
            raise ValueError(f"Invalid player mark: {player}")

        new_cells = list(self.cells)
        new_cells[cell] = player
        return Board(size=self.size, cells=tuple(new_cells))

    def check_winner(self) -> tuple[str, tuple[int, ...]] | None:
        """Check if any player has won.

        Returns:
            Tuple of (winner_mark, winning_line_indices) or None if no winner.
        """
        for line in self._winning_lines:
            first = self.cells[line[0]]
            if first != EMPTY and all(self.cells[idx] == first for idx in line):
                return first, line
        return None

    def is_terminal(self) -> bool:
        """Check if game is over (winner found or board is full)."""
        if self.check_winner() is not None:
            return True
        return len(self.get_legal_moves()) == 0

    def is_draw(self) -> bool:
        """Check if game ended in a draw (full board and no winner)."""
        return self.check_winner() is None and len(self.get_legal_moves()) == 0

    def get_winner(self) -> str | None:
        """Convenience method returning winner mark or None."""
        win = self.check_winner()
        return win[0] if win is not None else None

    def to_grid(self) -> list[list[str]]:
        """Return 2D list representation of the board."""
        return [
            list(self.cells[r * self.size : (r + 1) * self.size])
            for r in range(self.size)
        ]

    def to_string(self) -> str:
        """Render ASCII board representation with 1-based indexing hints for empty cells."""
        lines: list[str] = []
        n = self.size
        divider = "---+" * (n - 1) + "---"
        for r in range(n):
            row_cells: list[str] = []
            for c in range(n):
                idx = r * n + c
                val = self.cells[idx]
                row_cells.append(val if val != EMPTY else str(idx + 1))
            lines.append(" " + " | ".join(row_cells) + " ")
            if r < n - 1:
                lines.append(divider)
        return "\n".join(lines)

    def __hash__(self) -> int:
        return hash((self.size, self.cells))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Board):
            return False
        return self.size == other.size and self.cells == other.cells

    def __repr__(self) -> str:
        return f"Board(size={self.size}, cells={self.cells})"
