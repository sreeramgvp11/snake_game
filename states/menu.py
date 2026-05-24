# states/menu.py
"""
Main Menu State Panel. Handles grid scroll animations, hovering button detections,
keyboard / mouse click navigations, and transitions.
"""

import pygame
import sys
import math
from states.base import BaseState
from config import SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_CYAN, COLOR_GREEN, COLOR_GRID, COLOR_TEXT_PRIMARY

class MenuState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        # Menu options layout list
        self.options = [
            {"text": "PLAY CLASSIC", "action": self.play_classic},
            {"text": "PLAY OBSTACLES", "action": self.play_obstacles},
            {"text": "SETTINGS", "action": self.go_settings},
            {"text": "HIGH SCORES", "action": self.go_highscores},
            {"text": "EXIT SYSTEM", "action": self.exit_game}
        ]
        self.hovered_index = 0
        self.y_scroll = 0  # Background scrolling accumulator
        
        # Menu button specs
        self.btn_width = 300
        self.btn_height = 45
        self.start_y = 260
        self.spacing = 60

    def play_classic(self):
        self.game.sound_manager.play("click")
        self.state_machine.change_state("play", mode="Classic")

    def play_obstacles(self):
        self.game.sound_manager.play("click")
        # Trigger an interactive map selection overlay or default to Box layout
        self.state_machine.change_state("play", mode="Box")

    def go_settings(self):
        self.game.sound_manager.play("click")
        self.state_machine.change_state("settings")

    def go_highscores(self):
        self.game.sound_manager.play("click")
        self.state_machine.change_state("highscores")

    def exit_game(self):
        self.game.sound_manager.play("click")
        pygame.quit()
        sys.exit()

    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        # Mouse selection hover checks
        for i in range(len(self.options)):
            by = self.start_y + i * self.spacing
            btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - self.btn_width // 2, by - self.btn_height // 2, self.btn_width, self.btn_height)
            if btn_rect.collidepoint(mouse_pos):
                if self.hovered_index != i:
                    self.hovered_index = i
                    self.game.sound_manager.play("click") # Tick blip on hover

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP or event.key == pygame.K_w:
                    self.hovered_index = (self.hovered_index - 1) % len(self.options)
                    self.game.sound_manager.play("click")
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    self.hovered_index = (self.hovered_index + 1) % len(self.options)
                    self.game.sound_manager.play("click")
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    self.options[self.hovered_index]["action"]()
                    
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left Click
                    for i, opt in enumerate(self.options):
                        by = self.start_y + i * self.spacing
                        btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - self.btn_width // 2, by - self.btn_height // 2, self.btn_width, self.btn_height)
                        if btn_rect.collidepoint(mouse_pos):
                            opt["action"]()

    def update(self):
        # 1. Background grid scroll speed calculation
        self.y_scroll = (self.y_scroll + 1.2) % 40  # Scroll by 1.2px per frame

    def draw(self, surface):
        # Fill deep black background
        surface.fill(self.game.config_module.COLOR_BG)

        # 1. Draw glowing space-grid background
        grid_color = COLOR_GRID
        grid_size = 40
        
        # Vertical grid lines
        for x in range(0, SCREEN_WIDTH, grid_size):
            pygame.draw.line(surface, grid_color, (x, 0), (x, SCREEN_HEIGHT), 1)
            
        # Scrolling Horizontal lines
        start_y = int(self.y_scroll) - grid_size
        for y in range(start_y, SCREEN_HEIGHT + grid_size, grid_size):
            pygame.draw.line(surface, grid_color, (0, y), (SCREEN_WIDTH, y), 1)

        # 2. Draw Pulsing Cyber title logo
        pulse = math.sin(pygame.time.get_ticks() * 0.003) * 3
        logo_y = 110 + int(pulse)
        
        # Outer glow title
        font_title = self.game.fonts.get("title", pygame.font.SysFont(None, 52))
        
        # Rendering double shadow for depth
        self.draw_text(surface, "RETRO_NEON SNAKE", font_title, (0, 0, 0), SCREEN_WIDTH // 2 + 3, logo_y + 3)
        self.draw_text(surface, "RETRO_NEON SNAKE", font_title, COLOR_GREEN, SCREEN_WIDTH // 2, logo_y)
        
        # Subtitle
        font_sub = self.game.fonts.get("title_sub", pygame.font.SysFont(None, 24))
        self.draw_text(surface, "--- CYBERPUNK EDITION v1.0.4 ---", font_sub, COLOR_CYAN, SCREEN_WIDTH // 2, logo_y + 45)

        # 3. Draw Options Buttons
        for i, opt in enumerate(self.options):
            by = self.start_y + i * self.spacing
            is_active = (self.hovered_index == i)
            accent = COLOR_GREEN if is_active else COLOR_CYAN
            self.draw_button(surface, opt["text"], SCREEN_WIDTH // 2, by, self.btn_width, self.btn_height, is_active, accent)

        # Draw developer signature footer
        font_text = self.game.fonts.get("text", pygame.font.SysFont(None, 16))
        self.draw_text(surface, "SYSTEM POWERED BY PYGAME CE - CREATED BY ANTIGRAVITY", font_text, COLOR_GRID, SCREEN_WIDTH // 2, SCREEN_HEIGHT - 20)
