"""Tests for 4x4 boards and heuristics."""

from arena.board import Board
from arena.config import PLAYER_O, PLAYER_X
from arena.heuristics import evaluate_board


def test_board_4x4_lines():
    b = Board(size=4)
    assert b.total_cells == 16
    assert len(b.winning_lines) == 10  # 4 rows, 4 cols, 2 diagonals


def test_heuristics_evaluation():
    # Empty board
    b_empty = Board(size=4)
    assert evaluate_board(b_empty, PLAYER_X) == 0

    # Winning terminal position for X
    cells = [
        "X",
        "X",
        "X",
        "X",
        " ",
        " ",
        " ",
        " ",
        " ",
        " ",
        " ",
        " ",
        " ",
        " ",
        " ",
        " ",
    ]
    b_win = Board(size=4, cells=tuple(cells))
    assert evaluate_board(b_win, PLAYER_X) == 1000
    assert evaluate_board(b_win, PLAYER_O) == -1000

    # Threat evaluation
    threat_cells = [
        "X",
        "X",
        "X",
        " ",
        "O",
        "O",
        " ",
        " ",
        " ",
        " ",
        " ",
        " ",
        " ",
        " ",
        " ",
        " ",
    ]
    b_threat = Board(size=4, cells=tuple(threat_cells))
    score = evaluate_board(b_threat, PLAYER_X)
    assert score > 0
