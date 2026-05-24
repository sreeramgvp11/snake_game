# config.py
"""
Central configuration file containing colors, dimensions, gameplay variables,
and custom visual theme definitions for the Production-Level Snake Game.
"""

import pygame

# --- Window Configurations ---
WINDOW_TITLE = "RetroNeon Snake: Cyber Edition"
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# --- Grid Dimensions ---
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = (SCREEN_HEIGHT - 60) // GRID_SIZE  # Reserve top 60px for HUD
HUD_HEIGHT = 60

# --- Gameplay Settings ---
DEFAULT_SPEED = 10  # Grid steps per second
SPEED_INCREMENT = 0.5
MAX_SPEED = 25

# --- Color Palette (Cyberpunk / Neon-Retro Theme) ---
COLOR_BG = (10, 14, 23)        # Deep space dark slate
COLOR_GRID = (18, 26, 42)      # Subtle glowing grid lines
COLOR_HUD_BG = (15, 22, 36)    # Dark slate HUD panel
COLOR_HUD_BORDER = (0, 229, 255) # Electric cyan border
COLOR_TEXT_PRIMARY = (255, 255, 255)
COLOR_TEXT_SECONDARY = (139, 148, 158) # Quiet grey

# Glow & Neon Accents
COLOR_CYAN = (0, 229, 255)
COLOR_GREEN = (57, 255, 20)     # Bright neon green
COLOR_GREEN_GLOW = (20, 150, 10, 100) # Semi-transparent green for trail
COLOR_RED = (255, 7, 58)        # Neon blood red
COLOR_RED_GLOW = (150, 10, 20, 100)
COLOR_GOLD = (255, 215, 0)      # Rich liquid gold
COLOR_GOLD_GLOW = (150, 120, 0, 100)
COLOR_PURPLE = (189, 0, 255)    # Radioactive purple
COLOR_PURPLE_GLOW = (100, 0, 150, 100)

COLOR_SHADOW = (5, 7, 12)
COLOR_UI_PANEL = (22, 30, 49)   # Main panel for menus
COLOR_UI_HOVER = (32, 44, 72)
COLOR_SLIDER_BG = (35, 47, 72)
COLOR_SLIDER_FG = (0, 229, 255)

# --- Food Configurations ---
FOOD_TYPES = {
    "apple": {
        "color": COLOR_RED,
        "score_val": 100,
        "growth": 1,
        "spawn_chance": 0.8,
        "name": "Ruby Apple"
    },
    "golden_apple": {
        "color": COLOR_GOLD,
        "score_val": 300,
        "growth": 2,
        "spawn_chance": 0.1,
        "name": "Matrix Core"
    },
    "mushroom": {
        "color": COLOR_PURPLE,
        "score_val": -150,
        "growth": 0,  # doesn't grow, hurts score/controls
        "spawn_chance": 0.1,
        "name": "Toxic Core"
    }
}

# --- Game Level Layouts ---
MAP_LAYOUTS = {
    "Classic": [],
    "Box": [
        # Border walls (excluding standard screen wrap handles)
        {"x": x, "y": 0} for x in range(GRID_WIDTH)
    ] + [
        {"x": x, "y": GRID_HEIGHT - 1} for x in range(GRID_WIDTH)
    ] + [
        {"x": 0, "y": y} for y in range(1, GRID_HEIGHT - 1)
    ] + [
        {"x": GRID_WIDTH - 1, "y": y} for y in range(1, GRID_HEIGHT - 1)
    ],
    "Maze": [
        # Symmetric blocks
        {"x": 10, "y": y} for y in range(5, 12)
    ] + [
        {"x": 30, "y": y} for y in range(5, 12)
    ] + [
        {"x": 10, "y": y} for y in range(18, 25)
    ] + [
        {"x": 30, "y": y} for y in range(18, 25)
    ] + [
        {"x": x, "y": 14} for x in range(13, 27)
    ],
    "Cross": [
        {"x": GRID_WIDTH // 2, "y": y} for y in range(3, GRID_HEIGHT - 3) if y not in (GRID_HEIGHT // 2, GRID_HEIGHT // 2 - 1, GRID_HEIGHT // 2 + 1)
    ] + [
        {"x": x, "y": GRID_HEIGHT // 2} for x in range(4, GRID_WIDTH - 4) if x not in (GRID_WIDTH // 2, GRID_WIDTH // 2 - 1, GRID_WIDTH // 2 + 1)
    ]
}
