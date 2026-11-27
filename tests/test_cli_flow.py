"""Tests for CLI interaction flows, hints, replay, and mock games."""

from unittest.mock import patch

from arena.board import Board
from arena.cli import (
    get_human_move,
    play_cli_game,
    replay_game,
    setup_logger,
    show_hint,
)


def test_cli_get_human_move():
    b = Board(size=3)
    with patch("builtins.input", side_effect=["5"]):
        move = get_human_move(b)
        assert move == 4

    with patch("builtins.input", side_effect=["h"]):
        move = get_human_move(b)
        assert move == -1

    with patch("builtins.input", side_effect=["u"]):
        move = get_human_move(b)
        assert move == -2

    with patch("builtins.input", side_effect=["q"]):
        move = get_human_move(b)
        assert move is None


def test_cli_show_hint_and_replay(capsys):
    b = Board(size=3)
    show_hint(b, "X", "alphabeta")
    out = capsys.readouterr().out
    assert "[HINT]" in out

    # Replay
    history = [(4, "X"), (0, "O")]
    replay_game(history, size=3)
    out2 = capsys.readouterr().out
    assert "GAME REPLAY" in out2


def test_cli_quit_game():
    logger = setup_logger(debug=True)

    class MockArgs:
        size = 3
        difficulty = "easy"
        algo = "alphabeta"
        player = "X"
        first = "human"
        memo = False
        debug = True

    # User quits immediately
    with patch("builtins.input", side_effect=["q"]):
        play_cli_game(MockArgs(), logger)


def test_cli_ai_wins_loop():
    logger = setup_logger(debug=True)

    class MockArgs:
        size = 3
        difficulty = "hard"
        algo = "alphabeta"
        player = "O"
        first = "ai"
        memo = False
        debug = True

    # User plays legal moves until game over, then 'n' to replay prompt
    moves = ["2", "3", "4", "6", "7", "8", "n"]
    with patch("builtins.input", side_effect=moves):
        try:
            play_cli_game(MockArgs(), logger)
        except (StopIteration, SystemExit):
            pass
