"""Tests for plain Minimax search algorithm."""

from arena.board import Board
from arena.config import DRAW_SCORE, PLAYER_O, PLAYER_X, WIN_SCORE_BASE
from arena.minimax import Minimax


def test_minimax_immediate_win():
    # X has winning move at cell 2
    cells = ("X", "X", " ", "O", "O", " ", " ", " ", " ")
    b = Board(size=3, cells=cells)
    mm = Minimax()
    score, move = mm.search(b, PLAYER_X)
    assert move == 2
    assert score == WIN_SCORE_BASE - 1


def test_minimax_blocks_opponent_immediate_win():
    # O threatens to win at cell 2; X must block
    cells = ("O", "O", " ", "X", " ", " ", " ", " ", " ")
    b = Board(size=3, cells=cells)
    mm = Minimax()
    _, move = mm.search(b, PLAYER_X)
    assert move == 2


def test_minimax_draw_outcome():
    # Symmetric position leading to forced draw
    cells = ("X", "O", "X", " ", "O", " ", " ", "X", " ")
    b = Board(size=3, cells=cells)
    mm = Minimax()
    score, _ = mm.search(b, PLAYER_O)
    assert score == DRAW_SCORE


def test_minimax_with_memoization():
    b = Board(size=3)
    mm_no_memo = Minimax(use_memo=False)
    _, m1 = mm_no_memo.search(b, PLAYER_X)
    nodes_no_memo = mm_no_memo.nodes_explored

    mm_memo = Minimax(use_memo=True)
    _, m2 = mm_memo.search(b, PLAYER_X)
    nodes_memo = mm_memo.nodes_explored

    # Memoization must drastically reduce explored states
    assert nodes_memo < nodes_no_memo
    assert m1 is not None and m2 is not None


def test_minimax_evaluate_all_moves():
    cells = ("X", "X", " ", "O", " ", " ", " ", " ", " ")
    b = Board(size=3, cells=cells)
    mm = Minimax()
    evals = mm.evaluate_all_moves(b, PLAYER_X)
    # Cell 2 must be highest score
    assert evals[0][0] == 2
    assert evals[0][1] == WIN_SCORE_BASE - 1
