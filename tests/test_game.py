"""Tests for Game controller: turns, history, undo, serialization."""

from arena.config import PLAYER_O, PLAYER_X
from arena.game import Game


def test_game_flow():
    g = Game(size=3, starting_player=PLAYER_X)
    assert g.current_player == PLAYER_X
    assert not g.is_over

    assert g.play_move(0)
    assert g.current_player == PLAYER_O
    assert len(g.get_move_history()) == 1

    # Playing occupied cell
    assert not g.play_move(0)


def test_game_undo():
    g = Game(size=3, starting_player=PLAYER_X)
    g.play_move(0)  # X
    g.play_move(1)  # O

    assert len(g.history) == 2
    undone = g.undo(steps=2)
    assert undone == 2
    assert len(g.history) == 0
    assert g.current_player == PLAYER_X
    assert g.board.is_empty(0)
    assert g.board.is_empty(1)


def test_game_terminal_detection():
    g = Game(size=3, starting_player=PLAYER_X)
    # X wins row 0: 0, 1, 2
    g.play_move(0)  # X
    g.play_move(3)  # O
    g.play_move(1)  # X
    g.play_move(4)  # O
    g.play_move(2)  # X

    assert g.is_over
    assert g.winner == PLAYER_X
    assert g.winning_line == (0, 1, 2)
    assert not g.play_move(5)  # cannot play after game over


def test_game_serialization():
    g = Game(size=3, starting_player=PLAYER_X)
    g.play_move(4)  # X center
    g.play_move(0)  # O corner

    data = g.to_dict()
    g_reconstructed = Game.from_dict(data)

    assert g_reconstructed.size == g.size
    assert g_reconstructed.current_player == g.current_player
    assert g_reconstructed.board.cells == g.board.cells
    assert len(g_reconstructed.history) == 2
