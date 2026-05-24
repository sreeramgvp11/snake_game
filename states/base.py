# states/base.py
"""
Base abstract class for all states within the game FSM.
Defines standard interfaces and incorporates a centralized, beautiful UI styling system
(glowing buttons, text centering, interactive slider components) for all panels.
"""

import pygame
from config import (
    COLOR_CYAN, COLOR_UI_PANEL, COLOR_UI_HOVER, COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY, COLOR_SLIDER_BG, COLOR_SLIDER_FG
)

class BaseState:
    def __init__(self, game):
        self.game = game  # Reference to the main Game object
        self.state_machine = None  # Reference to parent FSM (assigned by add_state)

    def enter(self, *args, **kwargs):
        """Called immediately when transitioning into this state."""
        pass

    def exit(self):
        """Called immediately when transitioning out of this state."""
        pass

    def handle_events(self, events):
        """Processes pygame events in this state."""
        pass

    def update(self):
        """Updates game mechanics/states for this state."""
        pass

    def draw(self, surface):
        """Renders graphics to the display surface for this state."""
        pass

    # --- UI Design System Helper Functions ---

    def draw_text(self, surface, text, font, color, x, y, center=True):
        """Standardized text drawing helper."""
        text_surf = font.render(text, True, color)
        text_rect = text_surf.get_rect()
        if center:
            text_rect.center = (x, y)
        else:
            text_rect.topleft = (x, y)
        surface.blit(text_surf, text_rect)
        return text_rect

    def draw_button(self, surface, text, x, y, width, height, is_hovered, accent_color=COLOR_CYAN):
        """Renders a beautiful glassmorphic cyber-button with glowing hover outlines."""
        button_rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
        
        # Determine background color based on hover
        bg_color = COLOR_UI_HOVER if is_hovered else COLOR_UI_PANEL
        
        # 1. Draw glowing outer shadow if hovered
        if is_hovered:
            shadow_size = 4
            for r in range(shadow_size, 0, -1):
                # Glowing shadow layer
                alpha = int((1.0 - (r / shadow_size)) * 50)
                g_surf = pygame.Surface((width + r*2, height + r*2), pygame.SRCALPHA)
                pygame.draw.rect(g_surf, (accent_color[0], accent_color[1], accent_color[2], alpha), 
                                 (0, 0, width + r*2, height + r*2), border_radius=8 + r)
                surface.blit(g_surf, (button_rect.x - r, button_rect.y - r))

        # 2. Draw solid glassmorphic background
        pygame.draw.rect(surface, bg_color, button_rect, border_radius=8)
        
        # 3. Draw cyber accent outline
        outline_color = accent_color if is_hovered else COLOR_TEXT_SECONDARY
        pygame.draw.rect(surface, outline_color, button_rect, width=2, border_radius=8)
        
        # 4. Draw button text
        text_color = COLOR_TEXT_PRIMARY if is_hovered else COLOR_TEXT_SECONDARY
        font = self.game.fonts.get("button", pygame.font.SysFont(None, 24))
        self.draw_text(surface, text, font, text_color, x, y, center=True)
        
        return button_rect

    def draw_slider(self, surface, label, x, y, width, height, val_percentage, is_hovered):
        """Renders an interactive range slider with clean visual feedbacks."""
        # Main bounding box
        slider_rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
        
        # Draw Label
        font_label = self.game.fonts.get("text", pygame.font.SysFont(None, 20))
        self.draw_text(surface, label, font_label, COLOR_TEXT_PRIMARY, slider_rect.x, slider_rect.centery - 15, center=False)
        
        # Draw Percentage string
        val_str = f"{int(val_percentage * 100)}%"
        self.draw_text(surface, val_str, font_label, COLOR_TEXT_PRIMARY, slider_rect.right - 40, slider_rect.centery - 15, center=False)
        
        # Draw Bar Track
        track_rect = pygame.Rect(slider_rect.x, slider_rect.centery + 2, width - 40, 8)
        pygame.draw.rect(surface, COLOR_SLIDER_BG, track_rect, border_radius=4)
        
        # Draw Filled level track
        fill_width = int(track_rect.width * val_percentage)
        if fill_width > 0:
            fill_rect = pygame.Rect(track_rect.x, track_rect.y, fill_width, track_rect.height)
            pygame.draw.rect(surface, COLOR_SLIDER_FG, fill_rect, border_radius=4)
            
            # Subtle glow to fill track
            if is_hovered:
                glow_surf = pygame.Surface((fill_width + 4, track_rect.height + 4), pygame.SRCALPHA)
                pygame.draw.rect(glow_surf, (COLOR_SLIDER_FG[0], COLOR_SLIDER_FG[1], COLOR_SLIDER_FG[2], 80), 
                                 (0, 0, fill_width + 4, track_rect.height + 4), border_radius=6)
                surface.blit(glow_surf, (fill_rect.x - 2, fill_rect.y - 2))
                
        # Draw Handle Knob
        knob_x = track_rect.x + fill_width
        knob_y = track_rect.centery
        knob_radius = 8 if is_hovered else 6
        knob_color = COLOR_TEXT_PRIMARY if is_hovered else COLOR_SLIDER_FG
        pygame.draw.circle(surface, knob_color, (knob_x, knob_y), knob_radius)
        
        return track_rect
