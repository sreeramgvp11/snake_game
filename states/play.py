# states/play.py
"""
Active Gameplay State. Coordinates grid coordinates, game ticks,
input handling, collisions, food spawning, multipliers, visual FX,
HUD rendering, and states transitions.
"""

import pygame
import random
from states.base import BaseState
from entities.snake import Snake
from entities.food import Food
from entities.obstacle import ObstacleManager
import math
from config import (
    SCREEN_WIDTH, GRID_SIZE, GRID_WIDTH, GRID_HEIGHT, HUD_HEIGHT, DEFAULT_SPEED,
    SPEED_INCREMENT, MAX_SPEED, COLOR_HUD_BG, COLOR_HUD_BORDER,
    COLOR_GRID, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_CYAN, COLOR_GREEN, COLOR_RED, COLOR_GOLD
)

class PlayingState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        
        self.snake = None
        self.obstacle_manager = ObstacleManager()
        
        # Food inventory
        self.foods = []
        
        # Timers and progress tracking
        self.score = 0
        self.multiplier = 1
        self.combo_timer = 0  # Frame-based combo tracking
        self.game_speed = DEFAULT_SPEED
        
        # Grid movement timing accumulator
        self.move_timer = 0
        self.frame_count = 0
        
        # Mode options
        self.mode = "Classic"

    def enter(self, *args, **kwargs):
        """Initializes game variables and spawns starting entities."""
        self.mode = kwargs.get("mode", "Classic")
        
        # 1. Setup entities
        self.snake = Snake(GRID_WIDTH // 2, GRID_HEIGHT // 2)
        self.obstacle_manager.load_layout(self.mode)
        
        # 2. Reset progress
        self.score = 0
        self.multiplier = 1
        self.combo_timer = 0
        self.game_speed = DEFAULT_SPEED
        self.move_timer = 0
        self.frame_count = 0
        
        # Clear visual effects
        self.game.particle_system.particles.clear()
        
        # 3. Spawn starting foods
        self.foods = []
        self._spawn_food("apple")
        
        # Resume sound music loop
        self.game.sound_manager.play_music()

    def _spawn_food(self, food_type):
        """Helper to create and place food avoiding collision zones."""
        food = Food(food_type)
        
        # Aggregate occupied coordinates (snake body + map walls)
        occupied = list(self.snake.body) + self.obstacle_manager.get_all_cells()
        
        # Add positions of other active foods
        for f in self.foods:
            occupied.append([f.x, f.y])
            
        if food.randomize_position(occupied):
            self.foods.append(food)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                    self.game.sound_manager.play("click")
                    self.state_machine.change_state("pause", playing_state=self)
                else:
                    # Pass direction input to snake
                    self.snake.handle_keydown(event)

    def update(self):
        # Accumulate frame updates
        self.frame_count += 1
        
        # 1. Update Combo and Multipliers
        if self.combo_timer > 0:
            self.combo_timer -= 1
            if self.combo_timer <= 0:
                self.multiplier = 1
                
        # 2. Grid movement timing ticks
        # Calculate delta time based on game speed (ticks per second)
        # Assuming 60FPS target, move interval in frames is 60 / speed
        move_interval = 60 / self.game_speed
        self.move_timer += 1
        
        if self.move_timer >= move_interval:
            self.move_timer = 0
            self._game_tick()

        # 3. Update Visual FX Particles
        if self.game.highscore_manager.get_setting("particles", True):
            self.game.particle_system.update()

    def _game_tick(self):
        """Executes a single grid movement tick (physics update)."""
        # Move snake
        self.snake.update()

        # Check self-collision
        if self.snake.check_self_collision():
            self._handle_death()
            return

        head_x, head_y = self.snake.body[0]

        # Check obstacle wall collision
        if self.obstacle_manager.check_collision(head_x, head_y):
            self._handle_death()
            return

        # Check food collisions
        self._check_food_collisions(head_x, head_y)

    def _check_food_collisions(self, head_x, head_y):
        """Evaluates food intersections and applies mechanics/effects."""
        for food in list(self.foods):
            if food.x == head_x and food.y == head_y:
                self.foods.remove(food)
                
                # Apply growth
                if food.growth_factor > 0:
                    self.snake.grow(food.growth_factor)
                
                # Apply scores and combo multiplier mechanics
                points = food.score_value
                if points > 0:
                    points = int(points * self.multiplier)
                    self.score += points
                    
                    # Increase combo multiplier
                    self.multiplier = min(4, self.multiplier + 1)
                    self.combo_timer = 180  # 3 seconds to keep combo at 60 FPS
                else:
                    # Poison subtracts score directly
                    self.score = max(0, self.score + points)
                
                # Play audio trigger and spawn FX based on type
                px, py = food.get_pixel_coords()
                
                if food.type == "apple":
                    self.game.sound_manager.play("eat")
                    if self.game.highscore_manager.get_setting("particles", True):
                        self.game.particle_system.spawn_burst(px, py, COLOR_RED, 12)
                    
                    # Speed scaling
                    self.game_speed = min(MAX_SPEED, self.game_speed + SPEED_INCREMENT)
                    
                    # 10% chance to spawn a gold apple if none on screen
                    if not any(f.type == "golden_apple" for f in self.foods):
                        if random.random() < 0.15:
                            self._spawn_food("golden_apple")
                            
                    # 10% chance to spawn a toxic mushroom
                    if not any(f.type == "mushroom" for f in self.foods):
                        if random.random() < 0.12:
                            self._spawn_food("mushroom")

                    # Respawn standard apple
                    self._spawn_food("apple")
                    
                elif food.type == "golden_apple":
                    self.game.sound_manager.play("eat_gold")
                    # Golden apple triggers dynamic visual explosion & screen shake
                    if self.game.highscore_manager.get_setting("screen_shake", True):
                        self.game.screen_shake.trigger(8, 15)
                    if self.game.highscore_manager.get_setting("particles", True):
                        self.game.particle_system.spawn_burst(px, py, COLOR_GOLD, 30)
                        
                elif food.type == "mushroom":
                    self.game.sound_manager.play("poison")
                    # Poison triggers camera rumble, scramble controls, and small particles
                    if self.game.highscore_manager.get_setting("screen_shake", True):
                        self.game.screen_shake.trigger(6, 20)
                    if self.game.highscore_manager.get_setting("particles", True):
                        self.game.particle_system.spawn_burst(px, py, COLOR_RED, 15)
                    
                    # Scramble keyboard
                    self.snake.inverted_controls = True
                    self.snake.inverted_timer = 300  # 5 seconds at 60 FPS

    def _handle_death(self):
        """Triggers crash sequence and transitions to Game Over."""
        # Visual/audio collision triggers
        self.game.sound_manager.play("hit_wall")
        
        # Shake screen heavily
        if self.game.highscore_manager.get_setting("screen_shake", True):
            self.game.screen_shake.trigger(16, 25)
            
        # Spawn massive particle death burst at head position
        hx, hy = self.snake.get_head_pixels()
        if self.game.highscore_manager.get_setting("particles", True):
            self.game.particle_system.spawn_burst(hx, hy, COLOR_GREEN, 35)
            
        # Wait a brief moment to show particle burst before shifting
        self.state_machine.change_state("game_over", score=self.score, mode=self.mode)

    def draw(self, surface):
        # Fill grid workspace area
        surface.fill(self.game.config_module.COLOR_BG)

        # 1. Draw glowing grid coordinate helper ticks
        grid_color = COLOR_GRID
        for x in range(0, GRID_WIDTH * GRID_SIZE, GRID_SIZE):
            pygame.draw.line(surface, grid_color, (x, HUD_HEIGHT), (x, HUD_HEIGHT + GRID_HEIGHT * GRID_SIZE), 1)
        for y in range(0, GRID_HEIGHT * GRID_SIZE, GRID_SIZE):
            pygame.draw.line(surface, grid_color, (0, HUD_HEIGHT + y), (GRID_WIDTH * GRID_SIZE, HUD_HEIGHT + y), 1)

        # 2. Draw active entities
        self.obstacle_manager.draw(surface)
        self.snake.draw(surface)
        
        for food in self.foods:
            food.draw(surface, self.frame_count)

        # 3. Draw particles
        if self.game.highscore_manager.get_setting("particles", True):
            self.game.particle_system.draw(surface)

        # 4. Draw HUD Dashboard panel (Top 60px)
        hud_rect = pygame.Rect(0, 0, SCREEN_WIDTH, HUD_HEIGHT)
        pygame.draw.rect(surface, COLOR_HUD_BG, hud_rect)
        pygame.draw.line(surface, COLOR_HUD_BORDER, (0, HUD_HEIGHT - 2), (SCREEN_WIDTH, HUD_HEIGHT - 2), 2)

        # Draw HUD Content
        font_hud = self.game.fonts.get("hud", pygame.font.SysFont(None, 22))
        
        # Left Info: Score & Combo
        score_str = f"CORE_VAL: {self.score}"
        self.draw_text(surface, score_str, font_hud, COLOR_TEXT_PRIMARY, 20, HUD_HEIGHT // 2, center=False)
        
        # Combo Multiplier badge
        if self.multiplier > 1:
            # Combo text with pulse animation
            combo_pulse = 1.0 + 0.1 * math.sin(self.frame_count * 0.3)
            font_combo = self.game.fonts.get("hud_bold", pygame.font.SysFont(None, 24))
            combo_str = f"COMBO x{self.multiplier}"
            self.draw_text(surface, combo_str, font_combo, COLOR_GOLD, 160, HUD_HEIGHT // 2)

        # Middle Info: Game Mode
        mode_str = f"SYSTEM: {self.mode.upper()} ENGINE"
        self.draw_text(surface, mode_str, font_hud, COLOR_CYAN, SCREEN_WIDTH // 2, HUD_HEIGHT // 2)

        # Right Info: Highscore
        highscores = self.game.highscore_manager.get_highscores()
        best_score = highscores[0]["score"] if highscores else 0
        best_score = max(best_score, self.score)
        hs_str = f"SYSTEM_MAX: {best_score}"
        self.draw_text(surface, hs_str, font_hud, COLOR_GREEN, SCREEN_WIDTH - 20, HUD_HEIGHT // 2, center=False)
        # Reposition to right align manually
        hs_rect = font_hud.render(hs_str, True, COLOR_GREEN).get_rect()
        # Adjusted by drawing right aligned
        
        # Overwrite right text with precise right alignment
        pygame.draw.rect(surface, COLOR_HUD_BG, (SCREEN_WIDTH - 250, 0, 240, HUD_HEIGHT - 3))
        self.draw_text(surface, hs_str, font_hud, COLOR_GREEN, SCREEN_WIDTH - hs_rect.width - 20, HUD_HEIGHT // 2 - 8, center=False)

        # 5. Draw active powerups notifications
        if self.snake.inverted_controls:
            # Bottom banner for poison warnings
            warn_rect = pygame.Rect(0, HUD_HEIGHT, SCREEN_WIDTH, 20)
            pygame.draw.rect(surface, (189, 0, 255, 100), warn_rect)
            font_warn = self.game.fonts.get("text", pygame.font.SysFont(None, 16))
            
            # Flashing alert text
            alert_color = (255, 255, 255) if (self.frame_count // 15) % 2 == 0 else (189, 0, 255)
            self.draw_text(surface, "SYSTEM BUFFER WARNING: CONTROLS REVERSED! MALWARE CORRUPTING NAVIGATION", font_warn, alert_color, SCREEN_WIDTH // 2, HUD_HEIGHT + 10)
