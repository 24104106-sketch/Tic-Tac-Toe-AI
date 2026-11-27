"""Constants and default configuration for Minimax Arena."""

from typing import Final

# Board marks
EMPTY: Final[str] = " "
PLAYER_X: Final[str] = "X"
PLAYER_O: Final[str] = "O"

# Board defaults
DEFAULT_BOARD_SIZE: Final[int] = 3
MAX_BOARD_SIZE: Final[int] = 4

# Terminal scoring constants
WIN_SCORE_BASE: Final[int] = 10
LOSS_SCORE_BASE: Final[int] = -10
DRAW_SCORE: Final[int] = 0

# Depth limits for search
DEFAULT_4X4_DEPTH_LIMIT: Final[int] = 4

# Storage defaults
DEFAULT_DATA_FILE: Final[str] = "data/scoreboard.json"
DEFAULT_LOG_FILE: Final[str] = "logs/arena.log"
