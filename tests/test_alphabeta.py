"""Tests for Alpha-Beta Pruning search algorithm and equivalence with Minimax."""

from arena.alphabeta import AlphaBeta, get_ordered_moves
from arena.board import Board
from arena.config import PLAYER_O, PLAYER_X
from arena.minimax import Minimax


def test_move_ordering():
    b = Board(size=3)
    ordered = get_ordered_moves(b)
    # Center (4) should be first, then corners (0, 2, 6, 8)
    assert ordered[0] == 4
    assert set(ordered[1:5]) == {0, 2, 6, 8}


def test_alphabeta_vs_minimax_score_equivalence():
    positions = [
        # Empty
        (" ", " ", " ", " ", " ", " ", " ", " ", " "),
        # 1 move
        ("X", " ", " ", " ", " ", " ", " ", " ", " "),
        # 2 moves
        ("X", " ", " ", " ", "O", " ", " ", " ", " "),
        # 3 moves
        ("X", " ", " ", " ", "O", " ", " ", " ", "X"),
        # Mid-game
        ("X", "O", " ", " ", "X", " ", " ", " ", "O"),
    ]

    mm = Minimax()
    ab = AlphaBeta(move_ordering=True)

    for cells in positions:
        b = Board(size=3, cells=cells)
        for player in [PLAYER_X, PLAYER_O]:
            mm_score, _ = mm.search(b, player)
            ab_score, _ = ab.search(b, player)
            # Scores must be 100% mathematically identical
            assert mm_score == ab_score, (
                f"Mismatch on {cells} for {player}: MM {mm_score} vs AB {ab_score}"
            )


def test_alphabeta_pruning_reduces_nodes():
    b = Board(size=3)
    mm = Minimax(use_memo=False)
    ab = AlphaBeta(use_memo=False, move_ordering=True)

    mm.search(b, PLAYER_X)
    ab.search(b, PLAYER_X)

    # Alpha-Beta explores substantially fewer nodes than plain Minimax
    assert ab.nodes_explored < mm.nodes_explored
    assert ab.prune_count > 0


def test_alphabeta_evaluate_all_moves():
    cells = ("X", "X", " ", "O", " ", " ", " ", " ", " ")
    b = Board(size=3, cells=cells)
    ab = AlphaBeta()
    evals = ab.evaluate_all_moves(b, PLAYER_X)
    assert evals[0][0] == 2
