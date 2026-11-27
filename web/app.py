"""Flask web application for Minimax Arena.

Provides web GUI and JSON APIs:
- GET /: Web UI
- GET /health: Health check endpoint
- POST /api/new: Start new game session
- POST /api/move: Play human move
- POST /api/ai-move: Request AI move
- POST /api/undo: Undo human/AI move pair
- GET /api/hint: Best move suggestion
- GET /api/analysis: Per-move minimax score breakdown
- GET /api/stats: Scoreboard statistics
- GET /api/benchmark: Minimax vs Alpha-Beta benchmark results
"""

from __future__ import annotations

import os
import sys
import time
from typing import Any

# Ensure src/ is in sys.path when running web/app.py
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
src_path = os.path.join(project_root, "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from flask import Flask, jsonify, render_template, request, session

from arena.alphabeta import AlphaBeta
from arena.benchmark import run_standard_benchmarks
from arena.config import DEFAULT_BOARD_SIZE, PLAYER_O, PLAYER_X
from arena.difficulty import DifficultyAgent
from arena.game import Game
from arena.minimax import Minimax
from arena.storage import ScoreboardStorage

app = Flask(
    __name__,
    template_folder="templates",
    static_folder="static",
)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "minimax-arena-secret-key-2026")

storage = ScoreboardStorage()


def get_game_from_session() -> Game:
    """Retrieve or create Game instance for current session."""
    data = session.get("game_state")
    if data:
        try:
            return Game.from_dict(data)
        except Exception:
            pass
    game = Game(size=DEFAULT_BOARD_SIZE, starting_player=PLAYER_X)
    save_game_to_session(game)
    return game


def save_game_to_session(game: Game) -> None:
    """Persist Game state into session cookie."""
    session["game_state"] = game.to_dict()


@app.route("/", methods=["GET"])
def index() -> str:
    """Render main web UI."""
    return render_template("index.html")


@app.route("/health", methods=["GET"])
def health() -> Any:
    """Healthcheck endpoint for Docker / orchestration."""
    return jsonify({"status": "healthy", "service": "minimax-arena"}), 200


@app.route("/api/new", methods=["POST"])
def api_new() -> Any:
    """Start a new game session."""
    data = request.get_json(silent=True) or {}
    size = int(data.get("size", DEFAULT_BOARD_SIZE))
    if size not in (3, 4):
        return jsonify({"error": "Invalid board size. Must be 3 or 4."}), 400

    human_player = data.get("human_player", PLAYER_X)
    if human_player not in (PLAYER_X, PLAYER_O):
        return jsonify({"error": "Invalid human player. Must be X or O."}), 400

    first_mover = data.get("first_mover", "human")
    starting_player = (
        human_player
        if first_mover == "human"
        else (PLAYER_O if human_player == PLAYER_X else PLAYER_X)
    )

    game = Game(size=size, starting_player=starting_player)
    save_game_to_session(game)

    session["human_player"] = human_player
    session["difficulty"] = data.get("difficulty", "hard")
    session["algo"] = data.get("algo", "alphabeta")
    session["memo"] = bool(data.get("memo", False))

    return jsonify({"game": game.to_dict(), "human_player": human_player}), 200


@app.route("/api/move", methods=["POST"])
def api_move() -> Any:
    """Process human move on the board."""
    data = request.get_json(silent=True) or {}
    if "cell" not in data:
        return jsonify({"error": "Missing 'cell' parameter."}), 400

    try:
        cell = int(data["cell"])
    except ValueError:
        return jsonify({"error": "Cell must be an integer."}), 400

    game = get_game_from_session()
    human_player = session.get("human_player", PLAYER_X)

    if game.is_over:
        return jsonify({"error": "Game is already over."}), 400

    if game.current_player != human_player:
        return jsonify({"error": f"It is not {human_player}'s turn."}), 400

    if not game.board.is_valid_cell(cell):
        return jsonify({"error": f"Cell {cell} out of range."}), 400

    if not game.board.is_empty(cell):
        return jsonify({"error": f"Cell {cell} is already occupied."}), 400

    success = game.play_move(cell)
    save_game_to_session(game)

    # Check if game ended on human move
    if game.is_over:
        outcome = "win" if game.winner == human_player else "draw"
        storage.record_result(
            outcome, details={"size": game.size, "winner": game.winner}
        )

    return jsonify({"success": success, "game": game.to_dict()}), 200


@app.route("/api/ai-move", methods=["POST"])
def api_ai_move() -> Any:
    """Trigger AI move generation and apply it to the board."""
    game = get_game_from_session()
    if game.is_over:
        return jsonify({"error": "Game is already over."}), 400

    human_player = session.get("human_player", PLAYER_X)
    ai_mark = PLAYER_O if human_player == PLAYER_X else PLAYER_X

    if game.current_player != ai_mark:
        return jsonify(
            {"error": f"It is not AI's turn ({game.current_player} vs {ai_mark})."}
        ), 400

    difficulty = session.get("difficulty", "hard")
    algo = session.get("algo", "alphabeta")
    memo = session.get("memo", False)

    ai_agent = DifficultyAgent(
        level=difficulty,
        algo=algo,
        player=ai_mark,
        use_memo=memo,
    )

    t0 = time.perf_counter()
    move = ai_agent.select_move(game.board)
    t_ms = (time.perf_counter() - t0) * 1000.0

    if move is None:
        return jsonify({"error": "No legal moves available."}), 400

    game.play_move(move)
    save_game_to_session(game)

    if game.is_over:
        outcome = "loss" if game.winner == ai_mark else "draw"
        storage.record_result(
            outcome, details={"size": game.size, "winner": game.winner}
        )

    return jsonify(
        {
            "move": move,
            "nodes": ai_agent.nodes_explored,
            "time_ms": round(t_ms, 2),
            "game": game.to_dict(),
        }
    ), 200


@app.route("/api/undo", methods=["POST"])
def api_undo() -> Any:
    """Undo human + AI pair or last move."""
    game = get_game_from_session()
    # If it's human's turn now, undoing 2 steps returns to human turn
    steps = 2 if len(game.history) >= 2 else 1
    undone = game.undo(steps=steps)
    save_game_to_session(game)
    return jsonify({"undone": undone, "game": game.to_dict()}), 200


@app.route("/api/hint", methods=["GET"])
def api_hint() -> Any:
    """Suggest best move for the current player."""
    game = get_game_from_session()
    if game.is_over:
        return jsonify({"error": "Game is already over."}), 400

    algo = session.get("algo", "alphabeta")
    memo = session.get("memo", False)

    solver = (
        AlphaBeta(use_memo=memo, move_ordering=True)
        if algo == "alphabeta"
        else Minimax(use_memo=memo)
    )

    depth_limit = 4 if game.size > 3 else None
    evals = solver.evaluate_all_moves(
        game.board, game.current_player, depth_limit=depth_limit
    )
    if not evals:
        return jsonify({"error": "No legal moves."}), 400

    best_move, best_score = evals[0]
    return jsonify(
        {
            "recommended_cell": best_move,
            "score": best_score,
            "nodes": solver.nodes_explored,
            "evaluations": [{"cell": m, "score": s} for m, s in evals],
        }
    ), 200


@app.route("/api/analysis", methods=["GET"])
def api_analysis() -> Any:
    """Return minimax/alpha-beta evaluated score of every legal move on current board."""
    game = get_game_from_session()
    if game.is_over:
        return jsonify({"analysis": [], "is_over": True}), 200

    algo = session.get("algo", "alphabeta")
    memo = session.get("memo", False)

    solver = (
        AlphaBeta(use_memo=memo, move_ordering=True)
        if algo == "alphabeta"
        else Minimax(use_memo=memo)
    )

    depth_limit = 4 if game.size > 3 else None
    evals = solver.evaluate_all_moves(
        game.board, game.current_player, depth_limit=depth_limit
    )

    return jsonify(
        {
            "player": game.current_player,
            "algo": algo,
            "nodes_explored": solver.nodes_explored,
            "analysis": [{"cell": m, "score": s} for m, s in evals],
        }
    ), 200


@app.route("/api/stats", methods=["GET"])
def api_stats() -> Any:
    """Return scoreboard statistics and recent matches."""
    return jsonify(storage.load_data()), 200


@app.route("/api/stats/reset", methods=["POST"])
def api_stats_reset() -> Any:
    """Reset scoreboard statistics."""
    storage.reset_stats()
    return jsonify({"success": True, "stats": storage.get_stats()}), 200


@app.route("/api/benchmark", methods=["GET"])
def api_benchmark() -> Any:
    """Run and return Minimax vs Alpha-Beta benchmark comparisons."""
    results = run_standard_benchmarks()
    return jsonify({"results": results}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
