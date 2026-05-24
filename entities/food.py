# entities/food.py
"""
Food items inside the Snake game grid. Integrates standard apples,
matrix cores (golden apple with multipliers), and toxic mushrooms (poison)
with dynamic pulsing visual scales and glowing overlays.
"""

import pygame
import random
import math
from config import (
    GRID_SIZE, GRID_WIDTH, GRID_HEIGHT, HUD_HEIGHT,
    COLOR_RED, COLOR_GOLD, COLOR_PURPLE,
    COLOR_RED_GLOW, COLOR_GOLD_GLOW, COLOR_PURPLE_GLOW
)

class Food:
    def __init__(self, food_type="apple"):
        self.type = food_type
        self.x = 0
        self.y = 0
        
        # Load parameters based on type
        if self.type == "golden_apple":
            self.color = COLOR_GOLD
            self.glow_color = COLOR_GOLD_GLOW
            self.score_value = 300
            self.growth_factor = 2
        elif self.type == "mushroom":
            self.color = COLOR_PURPLE
            self.glow_color = COLOR_PURPLE_GLOW
            self.score_value = -150
            self.growth_factor = 0
        else:  # Standard apple
            self.type = "apple"
            self.color = COLOR_RED
            self.glow_color = COLOR_RED_GLOW
            self.score_value = 100
            self.growth_factor = 1

    def randomize_position(self, occupied_cells):
        """Spawns food at a random unoccupied grid coordinate."""
        for _ in range(100):  # Safety loop limit
            rx = random.randint(0, GRID_WIDTH - 1)
            ry = random.randint(0, GRID_HEIGHT - 1)
            
            if [rx, ry] not in occupied_cells:
                self.x = rx
                self.y = ry
                return True
        return False

    def get_pixel_coords(self):
        """Returns central pixel coordinates of the food."""
        px = self.x * GRID_SIZE + GRID_SIZE // 2
        py = self.y * GRID_SIZE + GRID_SIZE // 2 + HUD_HEIGHT
        return px, py

    def draw(self, surface, frame_count):
        """Draws a premium pulsing, glowing food item."""
        px, py = self.get_pixel_coords()
        
        # 1. Pulsing animation using sine wave
        pulse_scale = 1.0 + 0.15 * math.sin(frame_count * 0.15)
        radius = int((GRID_SIZE // 2 - 2) * pulse_scale)
        radius = max(3, min(GRID_SIZE // 2 + 3, radius))

        # 2. Draw soft glowing background halo
        glow_radius = int(radius * 2.2)
        glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
        
        # Draw dynamic layered glow ring
        for r in range(glow_radius, 3, -3):
            # Alpha fades as we go outwards
            alpha = int((1.0 - (r / glow_radius)) * 90)
            pygame.draw.circle(glow_surf, (self.glow_color[0], self.glow_color[1], self.glow_color[2], alpha), (glow_radius, glow_radius), r)
            
        surface.blit(glow_surf, (px - glow_radius, py - glow_radius))

        # 3. Draw core food item
        pygame.draw.circle(surface, self.color, (px, py), radius)
        
        # Draw a little white reflection/specular dot on top left
        specular_offset = int(radius * 0.4)
        specular_size = max(1, int(radius * 0.25))
        pygame.draw.circle(surface, (255, 255, 255), (px - specular_offset, py - specular_offset), specular_size)

        # 4. Special visual accents depending on item type
        if self.type == "golden_apple":
            # Add dynamic rotating sparks/orbit ring
            orbit_r = radius + 4
            orbit_angle = (frame_count * 0.08) % (2 * math.pi)
            ox = int(px + math.cos(orbit_angle) * orbit_r)
            oy = int(py + math.sin(orbit_angle) * orbit_r)
            pygame.draw.circle(surface, (255, 255, 255), (ox, oy), 2)
            
        elif self.type == "mushroom":
            # Draw radioactive specks inside mushroom cap
            speck_r = max(1, int(radius * 0.2))
            pygame.draw.circle(surface, (0, 0, 0), (px, py + int(radius * 0.3)), speck_r)
            pygame.draw.circle(surface, (255, 255, 255), (px + int(radius * 0.3), py), speck_r)
            pygame.draw.circle(surface, (255, 255, 255), (px - int(radius * 0.3), py + int(radius * 0.1)), speck_r)
