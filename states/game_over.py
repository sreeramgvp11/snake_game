# states/game_over.py
"""
Game Over State Panel. Handles crash outcomes, validates high scores,
collects player name keyboard entries with interactive cursor feedback,
and navigates restarts or menu aborts.
"""

import pygame
import math
from states.base import BaseState
from config import SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_CYAN, COLOR_GREEN, COLOR_RED, COLOR_GOLD, COLOR_UI_PANEL, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY

class GameOverState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        
        self.score = 0
        self.mode = "Classic"
        self.is_high_score = False
        self.submitted = False
        self.player_name = ""
        self.frame_count = 0

        # UI Navigation Buttons (rendered when not entering highscore or after submission)
        self.options = [
            {"text": "REPLAY SESSION", "action": self.replay},
            {"text": "EXIT TO MAIN MENU", "action": self.go_menu}
        ]
        self.hovered_index = 0
        
        self.btn_width = 280
        self.btn_height = 40
        self.start_y = 380
        self.spacing = 55

    def enter(self, *args, **kwargs):
        """Loads score details and initializes highscore capture states."""
        self.score = kwargs.get("score", 0)
        self.mode = kwargs.get("mode", "Classic")
        self.frame_count = 0
        
        # Determine if score ranks in top 5
        self.is_high_score = self.game.highscore_manager.check_high_score(self.score)
        self.submitted = False
        self.player_name = ""
        self.hovered_index = 0
        
        # Stop active BGM music loop, play short game over trigger if desired
        pygame.mixer.music.stop()

    def replay(self):
        self.game.sound_manager.play("click")
        self.state_machine.change_state("play", mode=self.mode)

    def go_menu(self):
        self.game.sound_manager.play("click")
        self.state_machine.change_state("menu")

    def submit_score(self):
        """Saves player name and score to the highscores database."""
        name = self.player_name.strip()
        if not name:
            name = "SNAKE"
        self.game.highscore_manager.add_high_score(name, self.score)
        self.game.sound_manager.play("eat_gold")
        self.submitted = True

    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        # Bounding box hovers are active when buttons are visible
        buttons_visible = not self.is_high_score or self.submitted
        if buttons_visible:
            for i in range(len(self.options)):
                by = self.start_y + i * self.spacing
                btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - self.btn_width // 2, by - self.btn_height // 2, self.btn_width, self.btn_height)
                if btn_rect.collidepoint(mouse_pos):
                    if self.hovered_index != i:
                        self.hovered_index = i
                        self.game.sound_manager.play("click")

        for event in events:
            if event.type == pygame.KEYDOWN:
                # 1. High Score Input Typing flow
                if self.is_high_score and not self.submitted:
                    if event.key == pygame.K_RETURN:
                        self.submit_score()
                    elif event.key == pygame.K_BACKSPACE:
                        self.player_name = self.player_name[:-1]
                        self.game.sound_manager.play("click")
                    else:
                        # Capture character keys (A-Z, numbers, space, underscore)
                        unicode_char = event.unicode.upper()
                        # Allow standard character keyboard items, limit length to 12 chars
                        if len(self.player_name) < 12 and (unicode_char.isalnum() or unicode_char in (" ", "_", "-")):
                            self.player_name += unicode_char
                            self.game.sound_manager.play("click")
                            
                # 2. Regular button selection flow
                else:
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        self.hovered_index = (self.hovered_index - 1) % len(self.options)
                        self.game.sound_manager.play("click")
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.hovered_index = (self.hovered_index + 1) % len(self.options)
                        self.game.sound_manager.play("click")
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        self.options[self.hovered_index]["action"]()
                        
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and buttons_visible:
                    for i, opt in enumerate(self.options):
                        by = self.start_y + i * self.spacing
                        btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - self.btn_width // 2, by - self.btn_height // 2, self.btn_width, self.btn_height)
                        if btn_rect.collidepoint(mouse_pos):
                            opt["action"]()

    def update(self):
        self.frame_count += 1

    def draw(self, surface):
        # Fill black background
        surface.fill(self.game.config_module.COLOR_BG)

        # 1. Game Over Header
        font_header = self.game.fonts.get("title", pygame.font.SysFont(None, 48))
        self.draw_text(surface, "SYSTEM TERMINATED", font_header, COLOR_RED, SCREEN_WIDTH // 2, 80)
        
        pygame.draw.line(surface, COLOR_RED, (120, 120), (SCREEN_WIDTH - 120, 120), 2)

        # 2. Final Score Summary panel
        font_sub = self.game.fonts.get("button", pygame.font.SysFont(None, 24))
        self.draw_text(surface, f"SCORE RECORDED: {self.score}", font_sub, COLOR_TEXT_PRIMARY, SCREEN_WIDTH // 2, 160)
        self.draw_text(surface, f"LEVEL ENGINE: {self.mode.upper()}", font_sub, COLOR_TEXT_SECONDARY, SCREEN_WIDTH // 2, 195)

        # 3. Decision split: Highscore character typing VS Main options
        if self.is_high_score and not self.submitted:
            # Renders flashing banner
            glow = (1.0 + math.sin(self.frame_count * 0.25)) / 2.0
            glow_color = (
                int(COLOR_GOLD[0] * glow + 255 * (1 - glow)),
                int(COLOR_GOLD[1] * glow + 220 * (1 - glow)),
                int(COLOR_GOLD[2] * glow + 50 * (1 - glow))
            )
            
            self.draw_text(surface, "!!! NEW HIGH SCORE LOGGED !!!", font_sub, glow_color, SCREEN_WIDTH // 2, 245)
            
            # Subtitle prompt
            font_prompt = self.game.fonts.get("text", pygame.font.SysFont(None, 18))
            self.draw_text(surface, "ENTER PILOT IDENTIFIER (A-Z, 0-9) & PRESS ENTER:", font_prompt, COLOR_CYAN, SCREEN_WIDTH // 2, 275)

            # Renders glowing input box
            input_box = pygame.Rect(SCREEN_WIDTH // 2 - 180, 295, 360, 40)
            pygame.draw.rect(surface, COLOR_UI_PANEL, input_box, border_radius=6)
            pygame.draw.rect(surface, COLOR_GOLD, input_box, width=2, border_radius=6)
            
            # Print typing name
            # Append flashing cursor
            cursor = "_" if (self.frame_count // 20) % 2 == 0 else " "
            display_name = self.player_name + cursor
            
            font_name = self.game.fonts.get("button", pygame.font.SysFont(None, 24))
            self.draw_text(surface, display_name, font_name, COLOR_TEXT_PRIMARY, SCREEN_WIDTH // 2, 315)
            
        else:
            # Standard options buttons
            if self.is_high_score and self.submitted:
                self.draw_text(surface, "SYSTEM RECORD LOGGED SUCCESSFULLY.", font_sub, COLOR_GREEN, SCREEN_WIDTH // 2, 270)
            
            # Render Option navigation buttons
            for i, opt in enumerate(self.options):
                by = self.start_y + i * self.spacing
                is_active = (self.hovered_index == i)
                accent = COLOR_GREEN if is_active else COLOR_CYAN
                self.draw_button(surface, opt["text"], SCREEN_WIDTH // 2, by, self.btn_width, self.btn_height, is_active, accent)
