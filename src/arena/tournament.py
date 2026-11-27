"""Tournament simulator for AI vs AI matches and statistical evaluations."""

from __future__ import annotations

from typing import Any

from arena.agents import Agent
from arena.config import DEFAULT_BOARD_SIZE, PLAYER_O, PLAYER_X
from arena.game import Game


def run_match(
    agent_x: Agent,
    agent_o: Agent,
    size: int = DEFAULT_BOARD_SIZE,
) -> dict[str, Any]:
    """Run a single match between two agents.

    Args:
        agent_x: Agent playing X.
        agent_o: Agent playing O.
        size: Board dimension.

    Returns:
        Dictionary with winner, winning_line, and move_history.
    """
    game = Game(size=size, starting_player=PLAYER_X)
    agents = {PLAYER_X: agent_x, PLAYER_O: agent_o}

    while not game.is_over:
        current_agent = agents[game.current_player]
        move = current_agent.select_move(game.board)
        if move is None:
            break
        game.play_move(move)

    return {
        "winner": game.winner,
        "is_draw": (game.winner is None),
        "winning_line": game.winning_line,
        "history": game.get_move_history(),
    }


def run_tournament(
    agent_x: Agent,
    agent_o: Agent,
    num_games: int = 100,
    size: int = DEFAULT_BOARD_SIZE,
) -> dict[str, Any]:
    """Simulate N games between two agents and compile statistics.

    Args:
        agent_x: Agent playing X.
        agent_o: Agent playing O.
        num_games: Total games to play.
        size: Board dimension.

    Returns:
        Dictionary containing win/loss/draw counts and percentages.
    """
    x_wins = 0
    o_wins = 0
    draws = 0

    for _ in range(num_games):
        result = run_match(agent_x, agent_o, size=size)
        if result["winner"] == PLAYER_X:
            x_wins += 1
        elif result["winner"] == PLAYER_O:
            o_wins += 1
        else:
            draws += 1

    return {
        "total_games": num_games,
        "agent_x": agent_x.name,
        "agent_o": agent_o.name,
        "x_wins": x_wins,
        "o_wins": o_wins,
        "draws": draws,
        "x_win_pct": round((x_wins / num_games) * 100.0, 2),
        "o_win_pct": round((o_wins / num_games) * 100.0, 2),
        "draw_pct": round((draws / num_games) * 100.0, 2),
    }
