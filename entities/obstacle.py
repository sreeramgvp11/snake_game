# entities/obstacle.py
"""
Map Obstacles/Walls representing the maze grids. Integrates advanced visual connecting algorithms
to render adjacent wall cells as seamless cyber-security glowing grid barriers.
"""

import pygame
from config import GRID_SIZE, HUD_HEIGHT, COLOR_CYAN, COLOR_HUD_BG, MAP_LAYOUTS

class ObstacleManager:
    def __init__(self):
        self.walls = set()  # Set of tuple coordinates (x, y)
        self.active_layout_name = "Classic"

    def load_layout(self, layout_name):
        """Loads a specific maze configuration from config."""
        self.active_layout_name = layout_name
        self.walls.clear()
        
        layout = MAP_LAYOUTS.get(layout_name, [])
        for block in layout:
            self.walls.add((block["x"], block["y"]))

    def check_collision(self, x, y):
        """Returns True if the specified coordinate intersects with a wall block."""
        return (x, y) in self.walls

    def get_all_cells(self):
        """Returns a list of wall coordinates as list of [x, y]."""
        return [[w[0], w[1]] for w in self.walls]

    def draw(self, surface):
        """Draws the obstacles as unified neon barriers with connected cyber lines."""
        if not self.walls:
            return

        for wx, wy in self.walls:
            # Absolute pixel coords for cell
            px = wx * GRID_SIZE
            py = wy * GRID_SIZE + HUD_HEIGHT
            
            # Central filled core
            core_rect = pygame.Rect(px + 2, py + 2, GRID_SIZE - 4, GRID_SIZE - 4)
            pygame.draw.rect(surface, COLOR_HUD_BG, core_rect)
            
            # Outer neon frame (Cyan glowing barrier look)
            # To draw connecting lines, check adjacent neighbors
            neighbors = {
                "N": (wx, wy - 1) in self.walls,
                "S": (wx, wy + 1) in self.walls,
                "W": (wx - 1, wy) in self.walls,
                "E": (wx + 1, wy) in self.walls
            }
            
            # Draw glowing line accents based on neighbors (seamless network barrier)
            border_color = COLOR_CYAN
            border_width = 2
            
            # Draw North border if no North neighbor
            if not neighbors["N"]:
                pygame.draw.line(surface, border_color, (px, py), (px + GRID_SIZE - 1, py), border_width)
            # Draw South border if no South neighbor
            if not neighbors["S"]:
                pygame.draw.line(surface, border_color, (px, py + GRID_SIZE - 1), (px + GRID_SIZE - 1, py + GRID_SIZE - 1), border_width)
            # Draw West border if no West neighbor
            if not neighbors["W"]:
                pygame.draw.line(surface, border_color, (px, py), (px, py + GRID_SIZE - 1), border_width)
            # Draw East border if no East neighbor
            if not neighbors["E"]:
                pygame.draw.line(surface, border_color, (px + GRID_SIZE - 1, py), (px + GRID_SIZE - 1, py + GRID_SIZE - 1), border_width)

            # Draw small cybernetic accent point inside isolated corners
            if sum(neighbors.values()) == 0:
                pygame.draw.rect(surface, COLOR_CYAN, (px + 7, py + 7, GRID_SIZE - 14, GRID_SIZE - 14))
