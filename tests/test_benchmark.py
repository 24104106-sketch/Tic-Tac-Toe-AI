"""Tests for benchmark suite and scoreboard storage."""

from arena.benchmark import (
    format_benchmark_table,
    run_benchmark_position,
    run_standard_benchmarks,
)
from arena.board import Board
from arena.config import PLAYER_X
from arena.storage import ScoreboardStorage


def test_run_benchmark_position():
    b = Board(size=3)
    result = run_benchmark_position(b, player=PLAYER_X, name="Test Empty")
    assert result["score_equivalence"] is True
    assert result["minimax"]["nodes"] > result["alphabeta"]["nodes"]
    assert result["alphabeta"]["pruning_pct"] > 0


def test_run_standard_benchmarks_and_table():
    benchmarks = run_standard_benchmarks()
    assert len(benchmarks) >= 5
    table_str = format_benchmark_table(benchmarks)
    assert "Empty Board" in table_str
    assert "Pruned %" in table_str


def test_scoreboard_storage(tmp_path):
    temp_file = str(tmp_path / "test_scoreboard.json")
    storage = ScoreboardStorage(filepath=temp_file)

    stats = storage.get_stats()
    assert stats == {"wins": 0, "losses": 0, "draws": 0}

    # Record win
    stats = storage.record_result("win", details={"size": 3})
    assert stats["wins"] == 1

    # Record loss
    stats = storage.record_result("loss")
    assert stats["losses"] == 1

    # Record draw
    stats = storage.record_result("draw")
    assert stats["draws"] == 1

    # Reset
    storage.reset_stats()
    assert storage.get_stats() == {"wins": 0, "losses": 0, "draws": 0}
