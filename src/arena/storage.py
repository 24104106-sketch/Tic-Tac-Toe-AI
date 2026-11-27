"""JSON persistence of scoreboard and game history."""

from __future__ import annotations

import json
import os
from typing import Any

from arena.config import DEFAULT_DATA_FILE


class ScoreboardStorage:
    """Manages persistent scoreboard stats and match records."""

    def __init__(self, filepath: str = DEFAULT_DATA_FILE) -> None:
        """Initialize storage with a file path.

        Args:
            filepath: Path to the JSON data file.
        """
        self.filepath = filepath
        self._ensure_file_exists()

    def _ensure_file_exists(self) -> None:
        """Create directory and empty scoreboard if file doesn't exist."""
        dirname = os.path.dirname(self.filepath)
        if dirname and not os.path.exists(dirname):
            os.makedirs(dirname, exist_ok=True)
        if not os.path.exists(self.filepath):
            self.save_data({"stats": {"wins": 0, "losses": 0, "draws": 0}, "games": []})

    def load_data(self) -> dict[str, Any]:
        """Load data from JSON file safely."""
        try:
            with open(self.filepath, encoding="utf-8") as f:
                loaded = json.load(f)
                if isinstance(loaded, dict):
                    return loaded
                return {"stats": {"wins": 0, "losses": 0, "draws": 0}, "games": []}
        except (json.JSONDecodeError, OSError):
            return {"stats": {"wins": 0, "losses": 0, "draws": 0}, "games": []}

    def save_data(self, data: dict[str, Any]) -> None:
        """Save data to JSON file atomically."""
        temp_path = f"{self.filepath}.tmp"
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(temp_path, self.filepath)

    def record_result(
        self, outcome: str, details: dict[str, Any] | None = None
    ) -> dict[str, int]:
        """Record a game outcome: 'win' (human win), 'loss' (AI win), or 'draw'.

        Args:
            outcome: 'win', 'loss', or 'draw'.
            details: Optional game metadata (moves, timestamp, etc.).

        Returns:
            Updated stats dictionary.
        """
        data = self.load_data()
        stats = data.get("stats", {"wins": 0, "losses": 0, "draws": 0})
        if outcome == "win":
            stats["wins"] = stats.get("wins", 0) + 1
        elif outcome == "loss":
            stats["losses"] = stats.get("losses", 0) + 1
        elif outcome == "draw":
            stats["draws"] = stats.get("draws", 0) + 1

        data["stats"] = stats
        if details:
            games: list[dict[str, Any]] = data.get("games", [])
            games.append(details)
            # Retain last 50 games for replay/history
            data["games"] = games[-50:]

        self.save_data(data)

        res: dict[str, int] = {
            "wins": int(stats.get("wins", 0)),
            "losses": int(stats.get("losses", 0)),
            "draws": int(stats.get("draws", 0)),
        }
        return res

    def get_stats(self) -> dict[str, int]:
        """Return current win/loss/draw totals."""
        data = self.load_data()
        stats = data.get("stats", {})
        res: dict[str, int] = {
            "wins": int(stats.get("wins", 0)),
            "losses": int(stats.get("losses", 0)),
            "draws": int(stats.get("draws", 0)),
        }
        return res

    def reset_stats(self) -> None:
        """Clear scoreboard statistics and saved games."""
        self.save_data({"stats": {"wins": 0, "losses": 0, "draws": 0}, "games": []})
