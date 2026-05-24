# states/settings.py
"""
Settings State Panel. Allows players to configure Music and SFX volume levels,
toggle screen shake and particle rendering, with interactive sliders and instant saves.
"""

import pygame
from states.base import BaseState
from config import SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_CYAN, COLOR_GREEN, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY

class SettingsState(BaseState):
    def __init__(self, game):
        super().__init__(game)
        
        # Volumes (normalized percentages [0.0 - 1.0])
        self.music_vol = 0.5
        self.sfx_vol = 0.7
        self.shake_enabled = True
        self.particles_enabled = True

        # Slider coordinates
        self.slider_width = 300
        self.slider_height = 40
        self.start_y = 180
        self.spacing = 70

        # UI selections:
        # 0: Music slider, 1: SFX slider, 2: Screen Shake toggle, 3: Particles toggle, 4: Back Button
        self.hovered_index = 0
        self.dragging_music = False
        self.dragging_sfx = False

    def enter(self, *args, **kwargs):
        """Loads active configurations from manager."""
        self.music_vol = self.game.highscore_manager.get_setting("music_volume", 0.5)
        self.sfx_vol = self.game.highscore_manager.get_setting("sfx_volume", 0.7)
        self.shake_enabled = self.game.highscore_manager.get_setting("screen_shake", True)
        self.particles_enabled = self.game.highscore_manager.get_setting("particles", True)
        self.hovered_index = 0
        self.dragging_music = False
        self.dragging_sfx = False

    def save_settings(self):
        """Saves current fields back to local storage."""
        self.game.highscore_manager.set_setting("music_volume", self.music_vol)
        self.game.highscore_manager.set_setting("sfx_volume", self.sfx_vol)
        self.game.highscore_manager.set_setting("screen_shake", self.shake_enabled)
        self.game.highscore_manager.set_setting("particles", self.particles_enabled)
        
        # Sync volumes in sound engine
        self.game.sound_manager.update_volumes()

    def handle_events(self, events):
        mouse_pos = pygame.mouse.get_pos()
        
        # Compute bounding boxes for mouse hover checks
        music_y = self.start_y
        sfx_y = self.start_y + self.spacing
        shake_y = self.start_y + self.spacing * 2
        part_y = self.start_y + self.spacing * 3
        back_y = 480

        # Bounding box Rects
        rect_music = pygame.Rect(SCREEN_WIDTH // 2 - self.slider_width // 2, music_y - 20, self.slider_width, 40)
        rect_sfx = pygame.Rect(SCREEN_WIDTH // 2 - self.slider_width // 2, sfx_y - 20, self.slider_width, 40)
        rect_shake = pygame.Rect(SCREEN_WIDTH // 2 - 100, shake_y - 15, 200, 30)
        rect_part = pygame.Rect(SCREEN_WIDTH // 2 - 100, part_y - 15, 200, 30)
        rect_back = pygame.Rect(SCREEN_WIDTH // 2 - 120, back_y - 20, 240, 40)

        # Mouse position collision checking
        if rect_music.collidepoint(mouse_pos):
            self.hovered_index = 0
        elif rect_sfx.collidepoint(mouse_pos):
            self.hovered_index = 1
        elif rect_shake.collidepoint(mouse_pos):
            self.hovered_index = 2
        elif rect_part.collidepoint(mouse_pos):
            self.hovered_index = 3
        elif rect_back.collidepoint(mouse_pos):
            self.hovered_index = 4

        # Dragging handlers
        if self.dragging_music:
            # Map mouse X position to percentage
            rel_x = mouse_pos[0] - rect_music.x
            # The track width is smaller by 40px for value print space
            track_w = self.slider_width - 40
            pct = rel_x / track_w
            self.music_vol = max(0.0, min(1.0, pct))
            self.save_settings()
            
        elif self.dragging_sfx:
            rel_x = mouse_pos[0] - rect_sfx.x
            track_w = self.slider_width - 40
            pct = rel_x / track_w
            self.sfx_vol = max(0.0, min(1.0, pct))
            self.save_settings()

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left mouse press
                    if rect_music.collidepoint(mouse_pos):
                        self.dragging_music = True
                    elif rect_sfx.collidepoint(mouse_pos):
                        self.dragging_sfx = True
                    elif rect_shake.collidepoint(mouse_pos):
                        self.shake_enabled = not self.shake_enabled
                        self.game.sound_manager.play("click")
                        self.save_settings()
                    elif rect_part.collidepoint(mouse_pos):
                        self.particles_enabled = not self.particles_enabled
                        self.game.sound_manager.play("click")
                        self.save_settings()
                    elif rect_back.collidepoint(mouse_pos):
                        self.game.sound_manager.play("click")
                        self.state_machine.change_state("menu")
                        
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    self.dragging_music = False
                    self.dragging_sfx = False
                    
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.game.sound_manager.play("click")
                    self.state_machine.change_state("menu")
                    
                elif event.key == pygame.K_UP or event.key == pygame.K_w:
                    self.hovered_index = (self.hovered_index - 1) % 5
                    self.game.sound_manager.play("click")
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    self.hovered_index = (self.hovered_index + 1) % 5
                    self.game.sound_manager.play("click")
                    
                # Keyboard slider left/right adjust
                elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                    if self.hovered_index == 0:
                        self.music_vol = max(0.0, self.music_vol - 0.05)
                        self.save_settings()
                    elif self.hovered_index == 1:
                        self.sfx_vol = max(0.0, self.sfx_vol - 0.05)
                        self.game.sound_manager.play("click")
                        self.save_settings()
                elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                    if self.hovered_index == 0:
                        self.music_vol = min(1.0, self.music_vol + 0.05)
                        self.save_settings()
                    elif self.hovered_index == 1:
                        self.sfx_vol = min(1.0, self.sfx_vol + 0.05)
                        self.game.sound_manager.play("click")
                        self.save_settings()
                        
                # Toggle keys (Space/Enter)
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    if self.hovered_index == 2:
                        self.shake_enabled = not self.shake_enabled
                        self.game.sound_manager.play("click")
                        self.save_settings()
                    elif self.hovered_index == 3:
                        self.particles_enabled = not self.particles_enabled
                        self.game.sound_manager.play("click")
                        self.save_settings()
                    elif self.hovered_index == 4:
                        self.game.sound_manager.play("click")
                        self.state_machine.change_state("menu")

    def update(self):
        pass

    def draw(self, surface):
        # Fill deep background
        surface.fill(self.game.config_module.COLOR_BG)

        # Draw Settings Panel Banner
        font_title = self.game.fonts.get("title", pygame.font.SysFont(None, 40))
        self.draw_text(surface, "SYSTEM CONFIGURATIONS", font_title, COLOR_GREEN, SCREEN_WIDTH // 2, 70)
        
        # Grid accent line
        pygame.draw.line(surface, COLOR_CYAN, (100, 110), (SCREEN_WIDTH - 100, 110), 2)

        # Draw Settings components
        # 1. Music Slider
        music_y = self.start_y
        self.draw_slider(surface, "BGM BACKGROUND MUSIC", SCREEN_WIDTH // 2, music_y, 
                         self.slider_width, self.slider_height, self.music_vol, self.hovered_index == 0)
        
        # 2. SFX Slider
        sfx_y = self.start_y + self.spacing
        self.draw_slider(surface, "Crisp Sound Effects", SCREEN_WIDTH // 2, sfx_y, 
                         self.slider_width, self.slider_height, self.sfx_vol, self.hovered_index == 1)

        # 3. Dynamic Toggle Buttons
        # Screen Shake
        shake_y = self.start_y + self.spacing * 2
        font_text = self.game.fonts.get("text", pygame.font.SysFont(None, 20))
        self.draw_text(surface, "SCREEN SHAKE VIBRATION", font_text, COLOR_TEXT_SECONDARY, SCREEN_WIDTH // 2 - 150, shake_y, center=False)
        
        shake_status = "ENABLED [ON]" if self.shake_enabled else "DISABLED [OFF]"
        shake_color = COLOR_GREEN if self.shake_enabled else COLOR_TEXT_SECONDARY
        self.draw_button(surface, shake_status, SCREEN_WIDTH // 2 + 100, shake_y, 160, 30, self.hovered_index == 2, shake_color)

        # Particles
        part_y = self.start_y + self.spacing * 3
        self.draw_text(surface, "NEON PARTICLE BURSTS", font_text, COLOR_TEXT_SECONDARY, SCREEN_WIDTH // 2 - 150, part_y, center=False)
        
        part_status = "ENABLED [ON]" if self.particles_enabled else "DISABLED [OFF]"
        part_color = COLOR_GREEN if self.particles_enabled else COLOR_TEXT_SECONDARY
        self.draw_button(surface, part_status, SCREEN_WIDTH // 2 + 100, part_y, 160, 30, self.hovered_index == 3, part_color)

        # 4. Return Back Button
        back_y = 480
        back_accent = COLOR_GREEN if self.hovered_index == 4 else COLOR_CYAN
        self.draw_button(surface, "SAVE & RETURN TO MENU", SCREEN_WIDTH // 2, back_y, 300, 45, self.hovered_index == 4, back_accent)
