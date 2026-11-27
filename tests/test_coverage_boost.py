"""Additional tests for coverage: difficulty levels, minimax, and storage edge cases."""

from arena.board import Board
from arena.config import PLAYER_O, PLAYER_X
from arena.difficulty import DifficultyAgent
from arena.heuristics import evaluate_board
from arena.minimax import Minimax
from arena.storage import ScoreboardStorage


def test_difficulty_medium_smart_branch():
    b = Board(size=3, cells=("X", " ", " ", " ", "O", " ", " ", " ", " "))
    # Force multiple calls to cover random / shallow search branches
    agent_ab = DifficultyAgent(level="medium", algo="alphabeta", player=PLAYER_X)
    agent_mm = DifficultyAgent(level="medium", algo="minimax", player=PLAYER_O)

    for _ in range(5):
        m1 = agent_ab.select_move(b)
        assert m1 in b.get_legal_moves()
        m2 = agent_mm.select_move(b)
        assert m2 in b.get_legal_moves()


def test_difficulty_easy_greedy_branch():
    b = Board(size=3, cells=("X", "X", " ", " ", " ", " ", " ", " ", " "))
    agent = DifficultyAgent(level="easy", player=PLAYER_X)
    for _ in range(10):
        m = agent.select_move(b)
        assert m in b.get_legal_moves()


def test_minimax_evaluate_all_moves_direct():
    b = Board(size=3, cells=("X", "O", "X", "O", "X", " ", " ", " ", " "))
    mm = Minimax()
    results = mm.evaluate_all_moves(b, PLAYER_O)
    assert len(results) > 0


def test_heuristics_full_coverage():
    # Opponent threat
    cells_opp_threat = [
        "O",
        "O",
        "O",
        " ",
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
    ]
    b = Board(size=4, cells=tuple(cells_opp_threat))
    assert evaluate_board(b, PLAYER_X) < 0

    # Draw on 4x4 (no 4-in-a-row)
    draw_cells = [
        "X",
        "X",
        "O",
        "O",
        "O",
        "O",
        "X",
        "X",
        "X",
        "X",
        "O",
        "O",
        "O",
        "O",
        "X",
        "X",
    ]
    b_draw = Board(size=4, cells=tuple(draw_cells))
    assert b_draw.is_draw()
    assert evaluate_board(b_draw, PLAYER_X) == 0


def test_storage_history_limit(tmp_path):
    temp_file = str(tmp_path / "scoreboard_limit.json")
    storage = ScoreboardStorage(filepath=temp_file)
    for i in range(60):
        storage.record_result("win", details={"game_id": i})

    data = storage.load_data()
    assert len(data["games"]) == 50
