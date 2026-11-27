"""Tests for Flask web API endpoints and CLI functions."""

import json

from arena.cli import main, parse_args
from web.app import app


def test_web_health_endpoint():
    client = app.test_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    data = json.loads(resp.data)
    assert data["status"] == "healthy"


def test_web_index_page():
    client = app.test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"MINIMAX" in resp.data


def test_web_game_lifecycle():
    client = app.test_client()

    # 1. Start new game
    resp = client.post(
        "/api/new",
        json={
            "size": 3,
            "human_player": "X",
            "first_mover": "human",
            "difficulty": "hard",
        },
    )
    assert resp.status_code == 200
    data = json.loads(resp.data)
    assert data["human_player"] == "X"
    assert data["game"]["current_player"] == "X"

    # 2. Human Move
    resp = client.post("/api/move", json={"cell": 4})  # Center
    assert resp.status_code == 200
    data = json.loads(resp.data)
    assert data["game"]["cells"][4] == "X"
    assert data["game"]["current_player"] == "O"

    # 3. AI Move
    resp = client.post("/api/ai-move")
    assert resp.status_code == 200
    data = json.loads(resp.data)
    assert "move" in data
    assert data["game"]["current_player"] == "X"

    # 4. Hint
    resp = client.get("/api/hint")
    assert resp.status_code == 200
    hint_data = json.loads(resp.data)
    assert "recommended_cell" in hint_data

    # 5. Analysis
    resp = client.get("/api/analysis")
    assert resp.status_code == 200
    analysis_data = json.loads(resp.data)
    assert len(analysis_data["analysis"]) > 0

    # 6. Undo
    resp = client.post("/api/undo")
    assert resp.status_code == 200
    undo_data = json.loads(resp.data)
    assert undo_data["undone"] == 2


def test_web_invalid_inputs():
    client = app.test_client()
    # Invalid size
    resp = client.post("/api/new", json={"size": 5})
    assert resp.status_code == 400

    # Invalid human player
    resp = client.post("/api/new", json={"human_player": "Z"})
    assert resp.status_code == 400

    # Missing move parameter
    resp = client.post("/api/move", json={})
    assert resp.status_code == 400

    # Cell out of bounds
    resp = client.post("/api/move", json={"cell": 99})
    assert resp.status_code == 400


def test_web_stats_and_benchmark():
    client = app.test_client()
    resp = client.get("/api/stats")
    assert resp.status_code == 200
    stats = json.loads(resp.data)
    assert "stats" in stats

    resp = client.post("/api/stats/reset")
    assert resp.status_code == 200

    resp = client.get("/api/benchmark")
    assert resp.status_code == 200
    data = json.loads(resp.data)
    assert len(data["results"]) >= 5


def test_cli_parsing_and_modes():
    args = parse_args(
        ["--algo", "minimax", "--difficulty", "easy", "--player", "O", "--first", "ai"]
    )
    assert args.algo == "minimax"
    assert args.difficulty == "easy"
    assert args.player == "O"
    assert args.first == "ai"

    # Benchmark CLI flag runs cleanly
    assert main(["--benchmark"]) == 0

    # AI vs AI runs cleanly
    assert main(["--ai-vs-ai", "5", "--difficulty", "hard"]) == 0
