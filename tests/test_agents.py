"""Tests for agent implementations and difficulty levels."""

from arena.agents import AlphaBetaAgent, GreedyAgent, MinimaxAgent, RandomAgent
from arena.board import Board
from arena.config import PLAYER_X
from arena.difficulty import DifficultyAgent


def test_random_agent():
    agent = RandomAgent(player=PLAYER_X)
    b = Board(size=3)
    move = agent.select_move(b)
    assert move in b.get_legal_moves()


def test_greedy_agent_wins_or_blocks():
    agent = GreedyAgent(player=PLAYER_X)
    # Win immediately
    b_win = Board(size=3, cells=("X", "X", " ", "O", "O", " ", " ", " ", " "))
    assert agent.select_move(b_win) == 2

    # Block immediately
    b_block = Board(size=3, cells=("O", "O", " ", "X", " ", " ", " ", " ", " "))
    assert agent.select_move(b_block) == 2


def test_difficulty_agents():
    b = Board(size=3, cells=("O", "O", " ", "X", " ", " ", " ", " ", " "))

    # Hard agent must block
    hard_agent = DifficultyAgent(level="hard", algo="alphabeta", player=PLAYER_X)
    assert hard_agent.select_move(b) == 2

    # Medium agent also recognizes immediate block
    med_agent = DifficultyAgent(level="medium", algo="alphabeta", player=PLAYER_X)
    assert med_agent.select_move(b) == 2

    # Easy agent selects any legal move
    easy_agent = DifficultyAgent(level="easy", algo="alphabeta", player=PLAYER_X)
    move = easy_agent.select_move(b)
    assert move in b.get_legal_moves()


def test_minimax_and_alphabeta_agents():
    b = Board(size=3, cells=("X", "X", " ", "O", " ", " ", " ", " ", " "))
    mm_agent = MinimaxAgent(player=PLAYER_X)
    ab_agent = AlphaBetaAgent(player=PLAYER_X)

    assert mm_agent.select_move(b) == 2
    assert ab_agent.select_move(b) == 2
