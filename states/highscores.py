# states/highscores.py
"""
High Scores Leaderboard State Panel. Reads from HighScoreManager
and displays players' best matches as a modern, neon-cyber table.
"""

import pygame
from states.base import BaseState
from config import SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_CYAN, COLOR_GREEN, COLOR_GOLD, COLOR_PURPLE, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY

class HighScoresState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        self.btn_hovered = False

    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        # Bounding box for BACK button at y = 500
        btn_width, btn_height = 240, 40
        btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - btn_width // 2, 500 - btn_height // 2, btn_width, btn_height)
        
        self.btn_hovered = btn_rect.collidepoint(mouse_pos)

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and self.btn_hovered:
                    self.game.sound_manager.play("click")
                    self.state_machine.change_state("menu")
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    self.game.sound_manager.play("click")
                    self.state_machine.change_state("menu")

    def update(self):
        pass

    def draw(self, surface):
        # Fill background
        surface.fill(self.game.config_module.COLOR_BG)

        # Leaderboard title banner
        font_title = self.game.fonts.get("title", pygame.font.SysFont(None, 40))
        self.draw_text(surface, "CYBER CORE HIGH SCORES", font_title, COLOR_GREEN, SCREEN_WIDTH // 2, 70)
        
        # Grid accent line
        pygame.draw.line(surface, COLOR_CYAN, (100, 110), (SCREEN_WIDTH - 100, 110), 2)

        # Get top 5 scores
        scores = self.game.highscore_manager.get_highscores()

        # Render Table headers
        font_header = self.game.fonts.get("button", pygame.font.SysFont(None, 24))
        header_y = 150
        
        # Column alignments: Rank, Name, Score, Date
        self.draw_text(surface, "RANK", font_header, COLOR_CYAN, 180, header_y)
        self.draw_text(surface, "PILOT NAME", font_header, COLOR_CYAN, 300, header_y)
        self.draw_text(surface, "SCORE", font_header, COLOR_CYAN, 480, header_y)
        self.draw_text(surface, "SYSTEM DATE", font_header, COLOR_CYAN, 620, header_y)

        # Draw a divider line
        pygame.draw.line(surface, COLOR_TEXT_SECONDARY, (150, 175), (SCREEN_WIDTH - 150, 175), 1)

        # Print top rows
        font_row = self.game.fonts.get("text", pygame.font.SysFont(None, 20))
        start_y = 205
        spacing = 50

        for idx in range(5):
            curr_y = start_y + idx * spacing
            
            # Rank styling: Custom gold/silver/bronze accent coloring
            rank_str = f"0{idx + 1}"
            if idx == 0:
                rank_color = COLOR_GOLD  # Gold Champion
            elif idx == 1:
                rank_color = COLOR_CYAN  # Silver Cyber
            elif idx == 2:
                rank_color = COLOR_PURPLE # Bronze Shadow
            else:
                rank_color = COLOR_TEXT_SECONDARY
                
            # If we have an actual score entry
            if idx < len(scores):
                entry = scores[idx]
                
                # Check for dynamic visual highlighting
                row_txt_color = COLOR_TEXT_PRIMARY
                
                self.draw_text(surface, rank_str, font_row, rank_color, 180, curr_y)
                self.draw_text(surface, entry["name"], font_row, row_txt_color, 300, curr_y)
                self.draw_text(surface, f"{entry['score']}", font_row, row_txt_color, 480, curr_y)
                self.draw_text(surface, entry["date"], font_row, COLOR_TEXT_SECONDARY, 620, curr_y)
            else:
                # Fill empty slots elegantly
                self.draw_text(surface, rank_str, font_row, rank_color, 180, curr_y)
                self.draw_text(surface, "--- EMPTY ---", font_row, COLOR_TEXT_SECONDARY, 300, curr_y)
                self.draw_text(surface, "0", font_row, COLOR_TEXT_SECONDARY, 480, curr_y)
                self.draw_text(surface, "----------", font_row, COLOR_TEXT_SECONDARY, 620, curr_y)
                
            # Light horizontal row divider
            pygame.draw.line(surface, (20, 30, 48), (150, curr_y + 25), (SCREEN_WIDTH - 150, curr_y + 25), 1)

        # Back to Main Menu Button
        back_accent = COLOR_GREEN if self.btn_hovered else COLOR_CYAN
        self.draw_button(surface, "RETURN TO MAIN MENU", SCREEN_WIDTH // 2, 500, 260, 40, self.btn_hovered, back_accent)
