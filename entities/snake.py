# entities/snake.py
"""
The Snake game entity. Includes direction queueing (prevents double-turn self-collisions),
body growth, reverse controls toggle (mushroom effect), and premium neon-gradient visuals
with dynamic oriented eye rendering.
"""

import pygame
import math
from config import GRID_SIZE, GRID_WIDTH, GRID_HEIGHT, HUD_HEIGHT, COLOR_GREEN, COLOR_CYAN

class Snake:
    def __init__(self, start_x, start_y):
        self.reset(start_x, start_y)

    def reset(self, start_x, start_y):
        """Resets the snake to starting parameters."""
        # Snake segments stored as grid coordinates [x, y]
        # Element 0 is the head
        self.body = [
            [start_x, start_y],
            [start_x - 1, start_y],
            [start_x - 2, start_y]
        ]
        
        # Current direction of travel
        self.direction = [1, 0]  # Moving East/Right
        
        # Input queue to prevent rapid keypress double-turn suicide bug
        self.direction_queue = []
        
        # State modifiers
        self.grow_counter = 0
        self.inverted_controls = False
        self.inverted_timer = 0  # In frames

    def set_direction(self, new_dir):
        """Queues a direction change. Validates against self-collision/reversal."""
        # Reverse controls modifier (mushroom effect)
        if self.inverted_controls:
            new_dir = [-new_dir[0], -new_dir[1]]

        # Determine last active direction from queue or current heading
        last_dir = self.direction_queue[-1] if self.direction_queue else self.direction
        
        # Prevent 180-degree immediate reversal
        if new_dir[0] + last_dir[0] != 0 or new_dir[1] + last_dir[1] != 0:
            # Avoid queuing too many quick inputs (max 3)
            if len(self.direction_queue) < 3:
                self.direction_queue.append(new_dir)

    def handle_keydown(self, event, control_scheme="Arrows/WASD"):
        """Translates keyboard events into direction updates."""
        if event.key == pygame.K_UP or event.key == pygame.K_w:
            self.set_direction([0, -1])
        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
            self.set_direction([0, 1])
        elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
            self.set_direction([-1, 0])
        elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
            self.set_direction([1, 0])

    def grow(self, amount):
        """Commands the snake to grow by 'amount' segments on future steps."""
        self.grow_counter += amount

    def update(self):
        """Moves the snake one step along the grid, processes growth, and updates modifiers."""
        # Dequeue the next direction if one is available
        if self.direction_queue:
            self.direction = self.direction_queue.pop(0)

        # Calculate new head position
        head = self.body[0]
        new_head = [head[0] + self.direction[0], head[1] + self.direction[1]]

        # Wrap around borders (Standard Screen Wrap)
        new_head[0] = (new_head[0]) % GRID_WIDTH
        new_head[1] = (new_head[1]) % GRID_HEIGHT

        # Insert new head
        self.body.insert(0, new_head)

        # Handle growth
        if self.grow_counter > 0:
            self.grow_counter -= 1
        else:
            # Remove tail segment if not growing
            self.body.pop()

        # Update inverted controls timer
        if self.inverted_controls:
            self.inverted_timer -= 1
            if self.inverted_timer <= 0:
                self.inverted_controls = False

    def check_self_collision(self):
        """Returns True if the head occupies the same grid space as any body segment."""
        head = self.body[0]
        # Collision occurs if head coordinates are found in body parts 1+
        return head in self.body[1:]

    def get_head_pixels(self):
        """Returns the pixel center of the snake head."""
        x = self.body[0][0] * GRID_SIZE + GRID_SIZE // 2
        y = self.body[0][1] * GRID_SIZE + GRID_SIZE // 2 + HUD_HEIGHT
        return x, y

    def draw(self, surface):
        """Draws a stunning glowing neon-gradient snake with animated eyes."""
        # Length of body for gradient math
        body_len = len(self.body)
        
        # 1. Draw glowing background shadow for segments
        for i, segment in enumerate(self.body):
            # Calculate grid cell rect
            gx = segment[0] * GRID_SIZE
            gy = segment[1] * GRID_SIZE + HUD_HEIGHT
            
            # Glowing shadow size slightly larger
            shadow_size = GRID_SIZE + 4
            shadow_rect = pygame.Rect(gx - 2, gy - 2, shadow_size, shadow_size)
            
            # Semi-transparent alpha blend shadow
            # Head has strong shadow, tail has weaker shadow
            factor = 1.0 - (i / body_len)
            shadow_alpha = int(80 * factor)
            shadow_surf = pygame.Surface((shadow_size, shadow_size), pygame.SRCALPHA)
            
            # Interpolate glow color (Green -> Cyan)
            r_glow = int(COLOR_GREEN[0] * factor + COLOR_CYAN[0] * (1.0 - factor))
            g_glow = int(COLOR_GREEN[1] * factor + COLOR_CYAN[1] * (1.0 - factor))
            b_glow = int(COLOR_GREEN[2] * factor + COLOR_CYAN[2] * (1.0 - factor))
            
            pygame.draw.rect(shadow_surf, (r_glow, g_glow, b_glow, shadow_alpha), (0, 0, shadow_size, shadow_size), border_radius=6)
            surface.blit(shadow_surf, (gx - 2, gy - 2))

        # 2. Draw solid segments with rounded corners and gradient
        for i, segment in enumerate(self.body):
            gx = segment[0] * GRID_SIZE
            gy = segment[1] * GRID_SIZE + HUD_HEIGHT
            
            # Calculate gradient factor
            factor = 1.0 - (i / body_len)
            r = int(COLOR_GREEN[0] * factor + COLOR_CYAN[0] * (1.0 - factor))
            g = int(COLOR_GREEN[1] * factor + COLOR_CYAN[1] * (1.0 - factor))
            b = int(COLOR_GREEN[2] * factor + COLOR_CYAN[2] * (1.0 - factor))
            
            # Tapering thickness towards the tail for premium looks
            padding = int(i * 1.25 / body_len * 3)  # Larger i means more padding (smaller size)
            padding = min(5, padding)
            seg_size = GRID_SIZE - padding * 2
            
            seg_rect = pygame.Rect(gx + padding, gy + padding, seg_size, seg_size)
            
            # Draw head with extra roundness
            if i == 0:
                pygame.draw.rect(surface, (r, g, b), seg_rect, border_radius=8)
                
                # --- Dynamic Animated Eyes ---
                # Draw two black eyes with white pupils looking in moving direction
                head_x = gx + GRID_SIZE // 2
                head_y = gy + GRID_SIZE // 2
                
                dx, dy = self.direction
                eye_dist = 5  # Distance from head center
                eye_radius = 3
                pupil_radius = 1
                
                # Offsets for eyes depending on movement direction
                if dx != 0:  # Moving horizontal (Left/Right)
                    eye1_pos = (head_x + dx * 2, head_y - eye_dist)
                    eye2_pos = (head_x + dx * 2, head_y + eye_dist)
                else:  # Moving vertical (Up/Down)
                    eye1_pos = (head_x - eye_dist, head_y + dy * 2)
                    eye2_pos = (head_x + eye_dist, head_y + dy * 2)
                
                # Draw eye bases
                pygame.draw.circle(surface, (255, 255, 255), eye1_pos, eye_radius)
                pygame.draw.circle(surface, (255, 255, 255), eye2_pos, eye_radius)
                
                # Draw pupils
                pupil1_pos = (eye1_pos[0] + dx, eye1_pos[1] + dy)
                pupil2_pos = (eye2_pos[0] + dx, eye2_pos[1] + dy)
                pygame.draw.circle(surface, (0, 0, 0), pupil1_pos, pupil_radius)
                pygame.draw.circle(surface, (0, 0, 0), pupil2_pos, pupil_radius)
                
            else:
                # Body segments
                pygame.draw.rect(surface, (r, g, b), seg_rect, border_radius=5)
