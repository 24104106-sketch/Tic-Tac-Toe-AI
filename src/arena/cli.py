"""CLI entry point for Minimax Arena.

Supports playing against AI, benchmarking Minimax vs Alpha-Beta, and AI vs AI tournaments.
"""

from __future__ import annotations

import argparse
import logging
import sys
import time

from arena.alphabeta import AlphaBeta
from arena.benchmark import format_benchmark_table, run_standard_benchmarks
from arena.board import Board
from arena.config import DEFAULT_LOG_FILE, PLAYER_O, PLAYER_X
from arena.difficulty import DifficultyAgent
from arena.game import Game
from arena.minimax import Minimax
from arena.storage import ScoreboardStorage
from arena.tournament import run_tournament


def setup_logger(debug: bool = False) -> logging.Logger:
    """Configure arena logger."""
    import os

    os.makedirs(os.path.dirname(DEFAULT_LOG_FILE), exist_ok=True)

    level = logging.DEBUG if debug else logging.INFO
    logger = logging.getLogger("MinimaxArena")
    logger.setLevel(level)
    logger.handlers.clear()

    # File handler
    fh = logging.FileHandler(DEFAULT_LOG_FILE, encoding="utf-8")
    fh.setLevel(level)
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    fh.setFormatter(formatter)
    logger.addHandler(fh)

    return logger


def parse_args(args: list[str] | None = None) -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        prog="minimax-arena",
        description="Minimax Arena: Unbeatable Tic-Tac-Toe AI with Game Theory Search Algorithms",
    )
    parser.add_argument(
        "--algo",
        choices=["minimax", "alphabeta"],
        default="alphabeta",
        help="Search algorithm to use (default: alphabeta)",
    )
    parser.add_argument(
        "--difficulty",
        choices=["easy", "medium", "hard"],
        default="hard",
        help="Difficulty level (default: hard)",
    )
    parser.add_argument(
        "--player",
        choices=["X", "O"],
        default="X",
        help="Human player symbol (default: X)",
    )
    parser.add_argument(
        "--first",
        choices=["human", "ai"],
        default="human",
        help="Who moves first (default: human)",
    )
    parser.add_argument(
        "--size",
        type=int,
        choices=[3, 4],
        default=3,
        help="Board dimension (3 for 3x3, 4 for 4x4; default: 3)",
    )
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Run Minimax vs Alpha-Beta benchmark and exit",
    )
    parser.add_argument(
        "--ai-vs-ai",
        type=int,
        metavar="N",
        help="Run AI vs AI simulation of N games and exit",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Show scores and nodes explored per move",
    )
    parser.add_argument(
        "--memo",
        action="store_true",
        help="Enable memoization transposition table in search",
    )
    return parser.parse_args(args)


def get_human_move(board: Board) -> int | None:
    """Prompt human for a valid move index (1 to size*size)."""
    legal = board.get_legal_moves()
    max_cell = board.total_cells
    while True:
        try:
            raw = (
                input(
                    f"Enter move (1-{max_cell}) or 'h' for hint, 'u' to undo, 'q' to quit: "
                )
                .strip()
                .lower()
            )
            if raw == "q":
                return None
            if raw in ("h", "u"):
                return -1 if raw == "h" else -2

            cell_1 = int(raw)
            cell_0 = cell_1 - 1
            if cell_0 in legal:
                return cell_0
            print(
                f"Invalid move. Cell {cell_1} is either occupied or out of bounds. Try again."
            )
        except ValueError:
            print(
                f"Invalid input. Please enter a number between 1 and {max_cell}, 'h', 'u', or 'q'."
            )
        except (KeyboardInterrupt, EOFError):
            print("\nGame aborted by user.")
            sys.exit(0)


def show_hint(board: Board, player: str, algo: str) -> None:
    """Display hint with optimal move and move score evaluations."""
    solver = AlphaBeta(use_memo=True) if algo == "alphabeta" else Minimax(use_memo=True)
    all_moves = solver.evaluate_all_moves(board, player)
    if not all_moves:
        print("No legal moves available.")
        return

    best_move, best_score = all_moves[0]
    print(f"\n[HINT] Recommended move: Cell {best_move + 1} (Score: {best_score:+d})")
    print("Move analysis (all legal moves):")
    eval_strs = [f"Cell {m + 1}: {s:+d}" for m, s in all_moves]
    print(" | ".join(eval_strs))


def replay_game(history: list[tuple[int, str]], size: int) -> None:
    """Step through move history of the finished game."""
    print("\n=== GAME REPLAY ===")
    board = Board(size=size)
    print(board.to_string())
    for step, (move, player) in enumerate(history, 1):
        board = board.make_move(move, player)
        print(f"\nStep {step}: Player {player} moved to Cell {move + 1}")
        print(board.to_string())
        time.sleep(0.3)


def play_cli_game(args: argparse.Namespace, logger: logging.Logger) -> None:
    """Run an interactive CLI game session."""
    storage = ScoreboardStorage()
    size = args.size
    human_mark = args.player
    ai_mark = PLAYER_O if human_mark == PLAYER_X else PLAYER_X
    first_mover = human_mark if args.first == "human" else ai_mark

    ai_agent = DifficultyAgent(
        level=args.difficulty,
        algo=args.algo,
        player=ai_mark,
        use_memo=args.memo,
    )

    game = Game(size=size, starting_player=first_mover)

    stats = storage.get_stats()
    print("=" * 50)
    print("       WELCOME TO MINIMAX ARENA (UNBEATABLE AI)       ")
    print("=" * 50)
    print(
        f"Board size: {size}x{size} | Difficulty: {args.difficulty.upper()} | Algo: {args.algo.upper()}"
    )
    print(f"You: {human_mark} | AI: {ai_mark} | First move: {first_mover}")
    print(
        f"Scoreboard -> Wins: {stats['wins']} | Losses: {stats['losses']} | Draws: {stats['draws']}"
    )
    print("-" * 50)

    while not game.is_over:
        print(f"\n--- Turn: Player {game.current_player} ---")
        print(game.board.to_string())

        if game.current_player == human_mark:
            move = get_human_move(game.board)
            if move is None:
                print("Exiting game. Goodbye!")
                return
            if move == -1:  # Hint
                show_hint(game.board, human_mark, args.algo)
                continue
            if move == -2:  # Undo
                undone = game.undo(steps=2 if len(game.history) >= 2 else 1)
                print(f"Undid {undone} move(s).")
                continue

            game.play_move(move)
            logger.info("Human (%s) moved to cell %d", human_mark, move + 1)
        else:
            print(f"AI ({ai_mark}) is thinking...")
            t0 = time.perf_counter()
            move = ai_agent.select_move(game.board)
            t_ms = (time.perf_counter() - t0) * 1000.0

            if move is None:
                break

            game.play_move(move)
            print(
                f"AI chose Cell {move + 1} (time: {t_ms:.2f}ms, nodes: {ai_agent.nodes_explored})"
            )
            logger.info(
                "AI (%s) moved to cell %d | nodes=%d | time=%.2fms",
                ai_mark,
                move + 1,
                ai_agent.nodes_explored,
                t_ms,
            )

            if args.debug:
                solver = AlphaBeta() if args.algo == "alphabeta" else Minimax()
                scores = solver.evaluate_all_moves(game.board, ai_mark)
                print(f"[DEBUG] Analysis from AI perspective: {scores}")

    # Game finished
    print("\n" + "=" * 50)
    print("GAME OVER")
    print(game.board.to_string())

    outcome = "draw"
    if game.winner == human_mark:
        print(f"\nCONGRATULATIONS! You ({human_mark}) won!")
        if game.winning_line:
            print(f"Winning line: {[c + 1 for c in game.winning_line]}")
        outcome = "win"
    elif game.winner == ai_mark:
        print(f"\nAI ({ai_mark}) WINS! Better luck next time.")
        if game.winning_line:
            print(f"Winning line: {[c + 1 for c in game.winning_line]}")
        outcome = "loss"
    else:
        print("\nIT'S A DRAW! Well played.")
        outcome = "draw"

    new_stats = storage.record_result(
        outcome,
        details={
            "size": size,
            "difficulty": args.difficulty,
            "algo": args.algo,
            "winner": game.winner,
            "history": game.get_move_history(),
        },
    )
    print(
        f"Updated Scoreboard -> Wins: {new_stats['wins']} | Losses: {new_stats['losses']} | Draws: {new_stats['draws']}"
    )

    # Replay option
    try:
        ans = (
            input("\nWould you like to replay the moves step-by-step? (y/n): ")
            .strip()
            .lower()
        )
        if ans == "y":
            replay_game(game.get_move_history(), size)
    except (KeyboardInterrupt, EOFError):
        pass


def main(cli_args: list[str] | None = None) -> int:
    """Main CLI entry function."""
    args = parse_args(cli_args)
    logger = setup_logger(args.debug)

    if args.benchmark:
        print("\nRunning Minimax vs Alpha-Beta Benchmark...")
        results = run_standard_benchmarks()
        print(format_benchmark_table(results))
        return 0

    if args.ai_vs_ai:
        n = args.ai_vs_ai
        print(f"\nRunning AI vs AI Simulation ({n} games)...")
        agent_x = DifficultyAgent(
            level=args.difficulty, algo=args.algo, player=PLAYER_X, use_memo=args.memo
        )
        agent_o = DifficultyAgent(
            level=args.difficulty, algo=args.algo, player=PLAYER_O, use_memo=args.memo
        )
        summary = run_tournament(agent_x, agent_o, num_games=n, size=args.size)
        print("-" * 45)
        print(
            f"Agent X ({summary['agent_x']}) wins : {summary['x_wins']} ({summary['x_win_pct']}%)"
        )
        print(
            f"Agent O ({summary['agent_o']}) wins : {summary['o_wins']} ({summary['o_win_pct']}%)"
        )
        print(
            f"Draws                         : {summary['draws']} ({summary['draw_pct']}%)"
        )
        print("-" * 45)
        return 0

    play_cli_game(args, logger)
    return 0


if __name__ == "__main__":
    sys.exit(main())
