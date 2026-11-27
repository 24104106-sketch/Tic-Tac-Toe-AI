"""Exhaustive mathematical and computational proof that the Hard AI never loses.

Enumerates every possible sequence of legal human moves against the AI:
1. Human plays X (first mover), AI plays O.
2. Human plays O (second mover), AI plays X.
In all branches, the game must terminate either in a draw or an AI victory.
Also asserts that Hard vs Hard always ends in a draw.
"""

from arena.alphabeta import AlphaBeta
from arena.board import Board
from arena.config import PLAYER_O, PLAYER_X
from arena.difficulty import DifficultyAgent
from arena.tournament import run_match


def _simulate_all_human_first_games(board: Board, ai_solver: AlphaBeta) -> None:
    """Recursively explore all human moves from current board where human is X and AI is O."""
    if board.is_terminal():
        winner = board.get_winner()
        # AI must NEVER lose!
        assert winner != PLAYER_X, f"AI lost to human as O! Board: {board.cells}"
        return

    # Human (X) makes every legal move
    for human_move in board.get_legal_moves():
        board_after_human = board.make_move(human_move, PLAYER_X)
        if board_after_human.is_terminal():
            winner = board_after_human.get_winner()
            assert winner != PLAYER_X, (
                f"AI lost to human move {human_move}! Board: {board_after_human.cells}"
            )
            continue

        # AI (O) responds with optimal AlphaBeta move
        _, ai_move = ai_solver.search(board_after_human, PLAYER_O)
        assert ai_move is not None
        board_after_ai = board_after_human.make_move(ai_move, PLAYER_O)

        # Recurse
        _simulate_all_human_first_games(board_after_ai, ai_solver)


def _simulate_all_ai_first_games(board: Board, ai_solver: AlphaBeta) -> None:
    """Recursively explore all human moves from current board where AI is X (first) and human is O."""
    if board.is_terminal():
        winner = board.get_winner()
        # AI must NEVER lose!
        assert winner != PLAYER_O, f"AI lost to human as X! Board: {board.cells}"
        return

    # AI (X) plays optimal move
    _, ai_move = ai_solver.search(board, PLAYER_X)
    assert ai_move is not None
    board_after_ai = board.make_move(ai_move, PLAYER_X)

    if board_after_ai.is_terminal():
        winner = board_after_ai.get_winner()
        assert winner != PLAYER_O, f"AI lost as X! Board: {board_after_ai.cells}"
        return

    # Human (O) branches across every legal move
    for human_move in board_after_ai.get_legal_moves():
        board_after_human = board_after_ai.make_move(human_move, PLAYER_O)
        _simulate_all_ai_first_games(board_after_human, ai_solver)


def test_ai_unbeatable_human_plays_first():
    """Verify AI never loses across all possible game paths when human plays first (X)."""
    solver = AlphaBeta(use_memo=True, move_ordering=True)
    initial_board = Board(size=3)
    _simulate_all_human_first_games(initial_board, solver)


def test_ai_unbeatable_ai_plays_first():
    """Verify AI never loses across all possible game paths when AI plays first (X)."""
    solver = AlphaBeta(use_memo=True, move_ordering=True)
    initial_board = Board(size=3)
    _simulate_all_ai_first_games(initial_board, solver)


def test_hard_vs_hard_always_draws():
    """Verify that Hard AI vs Hard AI always results in a draw."""
    agent_x = DifficultyAgent(
        level="hard", algo="alphabeta", player=PLAYER_X, use_memo=True
    )
    agent_o = DifficultyAgent(
        level="hard", algo="alphabeta", player=PLAYER_O, use_memo=True
    )

    match_result = run_match(agent_x, agent_o, size=3)
    assert match_result["is_draw"] is True
    assert match_result["winner"] is None
