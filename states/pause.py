# states/pause.py
"""
Pause State overlay Panel. Draws a semi-transparent layer over the frozen game screen,
allowing players to Resume, Restart, or return to the Main Menu.
"""

import pygame
from states.base import BaseState
from config import SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_CYAN, COLOR_GREEN, COLOR_UI_PANEL, COLOR_UI_HOVER, COLOR_TEXT_PRIMARY

class PauseState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        
        self.playing_state = None  # Reference to frozen active gameplay state
        self.options = [
            {"text": "RESUME OPERATION", "action": self.resume},
            {"text": "RESTART SYSTEM", "action": self.restart},
            {"text": "ABORT TO MENU", "action": self.abort}
        ]
        self.hovered_index = 0
        
        # Dimensions
        self.panel_width = 360
        self.panel_height = 280
        self.btn_width = 280
        self.btn_height = 40
        self.start_y = SCREEN_HEIGHT // 2 - 20
        self.spacing = 55

    def enter(self, *args, **kwargs):
        """Receives reference of the current game state to resume safely."""
        self.playing_state = kwargs.get("playing_state")
        self.hovered_index = 0
        
        # Pause game music or fade volume slightly
        pygame.mixer.music.set_volume(self.game.highscore_manager.get_setting("music_volume", 0.5) * 0.3)

    def exit(self):
        """Restores normal music volumes."""
        pygame.mixer.music.set_volume(self.game.highscore_manager.get_setting("music_volume", 0.5))

    def resume(self):
        self.game.sound_manager.play("click")
        # Swap back to active playing state without resetting it
        self.state_machine.active_state = self.playing_state

    def restart(self):
        self.game.sound_manager.play("click")
        self.state_machine.change_state("play", mode=self.playing_state.mode)

    def abort(self):
        self.game.sound_manager.play("click")
        self.state_machine.change_state("menu")

    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        # Mouse selection check
        for i in range(len(self.options)):
            by = self.start_y + i * self.spacing
            btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - self.btn_width // 2, by - self.btn_height // 2, self.btn_width, self.btn_height)
            if btn_rect.collidepoint(mouse_pos):
                if self.hovered_index != i:
                    self.hovered_index = i
                    self.game.sound_manager.play("click")

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_p:
                    self.resume()
                elif event.key == pygame.K_UP or event.key == pygame.K_w:
                    self.hovered_index = (self.hovered_index - 1) % len(self.options)
                    self.game.sound_manager.play("click")
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    self.hovered_index = (self.hovered_index + 1) % len(self.options)
                    self.game.sound_manager.play("click")
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    self.options[self.hovered_index]["action"]()
                    
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    for i, opt in enumerate(self.options):
                        by = self.start_y + i * self.spacing
                        btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - self.btn_width // 2, by - self.btn_height // 2, self.btn_width, self.btn_height)
                        if btn_rect.collidepoint(mouse_pos):
                            opt["action"]()

    def update(self):
        pass

    def draw(self, surface):
        # 1. First draw the active frozen playing screen in the background
        if self.playing_state:
            self.playing_state.draw(surface)

        # 2. Draw semi-transparent dimming backdrop overlay
        dim_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        # Deep dimming gray overlay
        dim_surf.fill((8, 12, 21, 195))
        surface.blit(dim_surf, (0, 0))

        # 3. Draw Centered Glassmorphic Pause Dialog Panel
        panel_rect = pygame.Rect(SCREEN_WIDTH // 2 - self.panel_width // 2, SCREEN_HEIGHT // 2 - self.panel_height // 2, self.panel_width, self.panel_height)
        
        # Panel shadow
        p_shadow = pygame.Surface((self.panel_width + 8, self.panel_height + 8), pygame.SRCALPHA)
        pygame.draw.rect(p_shadow, (0, 229, 255, 30), (0, 0, self.panel_width + 8, self.panel_height + 8), border_radius=16)
        surface.blit(p_shadow, (panel_rect.x - 4, panel_rect.y - 4))
        
        # Panel background
        pygame.draw.rect(surface, COLOR_UI_PANEL, panel_rect, border_radius=12)
        pygame.draw.rect(surface, COLOR_CYAN, panel_rect, width=2, border_radius=12)

        # 4. Panel Header Title
        font_title = self.game.fonts.get("button", pygame.font.SysFont(None, 24))
        title_y = panel_rect.y + 40
        self.draw_text(surface, "SYSTEM PAUSED", font_title, COLOR_GREEN, SCREEN_WIDTH // 2, title_y)
        pygame.draw.line(surface, COLOR_CYAN, (SCREEN_WIDTH // 2 - 80, title_y + 15), (SCREEN_WIDTH // 2 + 80, title_y + 15), 1)

        # 5. Draw Interactive Dialog Buttons
        for i, opt in enumerate(self.options):
            by = self.start_y + i * self.spacing
            is_active = (self.hovered_index == i)
            accent = COLOR_GREEN if is_active else COLOR_CYAN
            self.draw_button(surface, opt["text"], SCREEN_WIDTH // 2, by, self.btn_width, self.btn_height, is_active, accent)
