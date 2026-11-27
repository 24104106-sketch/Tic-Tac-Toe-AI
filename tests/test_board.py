"""Tests for Board state, moves, winning lines, and draws."""

import pytest

from arena.board import Board
from arena.config import EMPTY, PLAYER_O, PLAYER_X


def test_board_initialization():
    b = Board(size=3)
    assert b.size == 3
    assert b.total_cells == 9
    assert b.cells == (EMPTY,) * 9
    assert len(b.get_legal_moves()) == 9
    assert not b.is_terminal()
    assert b.check_winner() is None


def test_invalid_board_size():
    with pytest.raises(ValueError):
        Board(size=2)
    with pytest.raises(ValueError):
        Board(size=3, cells=("X", "O"))  # length mismatch


def test_board_moves_and_immutability():
    b1 = Board(size=3)
    b2 = b1.make_move(0, PLAYER_X)

    # b1 is unaffected
    assert b1.cells[0] == EMPTY
    assert b2.cells[0] == PLAYER_X
    assert len(b2.get_legal_moves()) == 8


def test_invalid_move():
    b = Board(size=3)
    with pytest.raises(ValueError):
        b.make_move(-1, PLAYER_X)
    with pytest.raises(ValueError):
        b.make_move(9, PLAYER_X)
    with pytest.raises(ValueError):
        b.make_move(0, "Z")

    b_occupied = b.make_move(0, PLAYER_X)
    with pytest.raises(ValueError):
        b_occupied.make_move(0, PLAYER_O)


def test_all_eight_winning_lines_3x3():
    # 3 Rows
    for r in range(3):
        cells = [EMPTY] * 9
        for c in range(3):
            cells[r * 3 + c] = PLAYER_X
        b = Board(size=3, cells=tuple(cells))
        winner = b.check_winner()
        assert winner is not None
        assert winner[0] == PLAYER_X
        assert set(winner[1]) == {r * 3, r * 3 + 1, r * 3 + 2}

    # 3 Columns
    for c in range(3):
        cells = [EMPTY] * 9
        for r in range(3):
            cells[r * 3 + c] = PLAYER_O
        b = Board(size=3, cells=tuple(cells))
        winner = b.check_winner()
        assert winner is not None
        assert winner[0] == PLAYER_O
        assert set(winner[1]) == {c, c + 3, c + 6}

    # Main Diagonal
    b_diag1 = Board(size=3, cells=("X", " ", " ", " ", "X", " ", " ", " ", "X"))
    assert b_diag1.check_winner() == (PLAYER_X, (0, 4, 8))

    # Anti Diagonal
    b_diag2 = Board(size=3, cells=(" ", " ", "O", " ", "O", " ", "O", " ", " "))
    assert b_diag2.check_winner() == (PLAYER_O, (2, 4, 6))


def test_draw_detection():
    # Full board draw
    cells = ("X", "O", "X", "X", "O", "O", "O", "X", "X")
    b = Board(size=3, cells=cells)
    assert b.is_terminal()
    assert b.is_draw()
    assert b.check_winner() is None
    assert b.get_winner() is None


def test_to_grid_and_to_string():
    b = Board(size=3)
    grid = b.to_grid()
    assert len(grid) == 3
    assert len(grid[0]) == 3
    s = b.to_string()
    assert "1" in s and "9" in s
