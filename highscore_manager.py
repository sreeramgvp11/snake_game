# highscore_manager.py
"""
Handles JSON-based local storage for highscores and settings.
Ensures that player settings (visuals, volume) and top scores persist between sessions.
"""

import os
import json
from datetime import datetime

DEFAULT_DATA = {
    "settings": {
        "music_volume": 0.5,
        "sfx_volume": 0.7,
        "screen_shake": True,
        "particles": True
    },
    "highscores": [
        {"name": "CYBER_VIPER", "score": 2500, "date": "2026-05-23"},
        {"name": "GRID_RUNNER", "score": 1800, "date": "2026-05-23"},
        {"name": "NEON_HACKER", "score": 1200, "date": "2026-05-23"},
        {"name": "SNAKE_SHADOW", "score": 800, "date": "2026-05-23"},
        {"name": "RETRO_NOVICE", "score": 400, "date": "2026-05-23"}
    ]
}

class HighScoreManager:
    def __init__(self, base_dir):
        self.filepath = os.path.join(base_dir, "assets", "game_data.json")
        self.data = self._load_data()

    def _load_data(self):
        """Loads data from JSON file. Creates standard data if missing."""
        if not os.path.exists(self.filepath):
            self._save_data(DEFAULT_DATA)
            return DEFAULT_DATA.copy()
        
        try:
            with open(self.filepath, 'r') as f:
                data = json.load(f)
                # Ensure all key sections exist
                for key in DEFAULT_DATA:
                    if key not in data:
                        data[key] = DEFAULT_DATA[key]
                return data
        except Exception as e:
            print(f"Error loading game data: {e}. Resetting to defaults.")
            return DEFAULT_DATA.copy()

    def _save_data(self, data_to_save):
        """Saves current data to JSON file."""
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        try:
            with open(self.filepath, 'w') as f:
                json.dump(data_to_save, f, indent=4)
        except Exception as e:
            print(f"Error saving game data: {e}")

    # --- Settings Management ---
    def get_setting(self, key, default_val=None):
        return self.data["settings"].get(key, default_val)

    def set_setting(self, key, value):
        self.data["settings"][key] = value
        self._save_data(self.data)

    def get_settings(self):
        return self.data["settings"]

    # --- High Score Management ---
    def get_highscores(self):
        # Sort and return
        scores = self.data.get("highscores", [])
        return sorted(scores, key=lambda x: x["score"], reverse=True)

    def check_high_score(self, score):
        """Checks if a score qualifies for the top 5."""
        highscores = self.get_highscores()
        if len(highscores) < 5:
            return True
        return score > highscores[-1]["score"]

    def add_high_score(self, name, score):
        """Adds a high score and preserves only top 5 scores."""
        name = name.strip().upper()[:12]  # Limit name to 12 capitalized chars
        if not name:
            name = "PLAYER"
            
        new_entry = {
            "name": name,
            "score": score,
            "date": datetime.now().strftime("%Y-%m-%d")
        }
        
        scores = self.data.get("highscores", [])
        scores.append(new_entry)
        
        # Sort and keep top 5
        sorted_scores = sorted(scores, key=lambda x: x["score"], reverse=True)[:5]
        self.data["highscores"] = sorted_scores
        self._save_data(self.data)
