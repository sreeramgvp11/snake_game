# main.py
"""
Primary entrypoint for the Production-Level Neon Snake Game.
Initializes Pygame, builds/loads procedural audio assets, handles sound mixers,
defines font fallback lists, coordinates game loop updates, and implements camera screen-shake blits.
"""

import os
import sys
import pygame

# Import local components
import config
from audio_synth import verify_and_generate_assets
from highscore_manager import HighScoreManager
from particle import ParticleSystem, ScreenShake
from state_machine import StateMachine

# Import State Panels
from states.menu import MenuState
from states.play import PlayingState
from states.pause import PauseState
from states.settings import SettingsState
from states.highscores import HighScoresState
from states.game_over import GameOverState


class SoundManager:
    """Manages audio loading, volume scaling, and playback mixers."""
    def __init__(self, game):
        self.game = game
        self.sounds = {}
        self.audio_dir = os.path.join(self.game.base_dir, "assets", "audio")
        self._load_sounds()

    def _load_sounds(self):
        """Loads synthesized WAV files into memory."""
        sound_files = {
            "eat": "eat.wav",
            "eat_gold": "eat_gold.wav",
            "poison": "poison.wav",
            "hit_wall": "hit_wall.wav",
            "click": "click.wav"
        }
        
        for key, fname in sound_files.items():
            path = os.path.join(self.audio_dir, fname)
            if os.path.exists(path):
                try:
                    self.sounds[key] = pygame.mixer.Sound(path)
                except Exception as e:
                    print(f"Error loading sound {fname}: {e}")
            else:
                print(f"Sound file not found: {path}")

        # Set default BGM path
        self.bgm_path = os.path.join(self.audio_dir, "bgm.wav")
        self.update_volumes()

    def update_volumes(self):
        """Syncs SFX and Music volume levels in Pygame with game settings database."""
        sfx_vol = self.game.highscore_manager.get_setting("sfx_volume", 0.7)
        music_vol = self.game.highscore_manager.get_setting("music_volume", 0.5)
        
        # Set sound effects volumes
        for snd in self.sounds.values():
            snd.set_volume(sfx_vol)
            
        # Set music channel volume
        pygame.mixer.music.set_volume(music_vol)

    def play(self, sfx_name):
        """Plays a loaded SFX sound effect."""
        snd = self.sounds.get(sfx_name)
        if snd:
            snd.play()

    def play_music(self):
        """Loads and plays background music in loop mode."""
        if os.path.exists(self.bgm_path):
            try:
                # -1 means loop infinitely
                pygame.mixer.music.load(self.bgm_path)
                pygame.mixer.music.play(-1)
            except Exception as e:
                print(f"Error playing BGM music track: {e}")


class Game:
    """The central Game Engine wrapping system hardware interfaces and game loop execution."""
    def __init__(self):
        # Determine working path
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 1. Synthesize procedural audio assets first
        print("Initializing procedural assets loader...")
        verify_and_generate_assets(self.base_dir)
        print("Procedural assets successfully verified/generated.")

        # 2. Initialize Pygame subsystems
        pygame.init()
        pygame.mixer.init()
        
        # Set Window properties
        pygame.display.set_caption(config.WINDOW_TITLE)
        self.display_surface = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        
        # Double-buffer virtual game surface for dynamic screen shake rendering
        self.game_surface = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        
        self.clock = pygame.time.Clock()
        self.running = True

        # 3. Initialize Utility Managers
        self.config_module = config
        self.highscore_manager = HighScoreManager(self.base_dir)
        self.sound_manager = SoundManager(self)
        
        # Visual FX Systems
        self.particle_system = ParticleSystem()
        self.screen_shake = ScreenShake()

        # 4. Initialize OS fallbacks fonts loader
        self._load_fonts()

        # 5. Initialize finite state machine and register panels
        self.state_machine = StateMachine()
        self._register_states()
        
        # Set starting state
        self.state_machine.change_state("menu")

    def _load_fonts(self):
        """Loads OS system font fallbacks with maximum compatibility robustness."""
        self.fonts = {}
        
        # Priority fallback names list (supports Retro/Pixel and clean vector fonts)
        font_families = {
            "title": ["Consolas", "Courier New", "Lucida Console", "Impact", "Arial"],
            "title_sub": ["Consolas", "Courier New", "Lucida Console", "Arial"],
            "button": ["Consolas", "Courier New", "Lucida Console", "Trebuchet MS", "Arial"],
            "hud": ["Consolas", "Courier New", "Lucida Console", "Verdana", "Arial"],
            "hud_bold": ["Consolas", "Courier New", "Lucida Console", "Verdana", "Arial"],
            "text": ["Consolas", "Courier New", "Lucida Console", "Segoe UI", "Arial"]
        }
        
        font_sizes = {
            "title": 42,
            "title_sub": 18,
            "button": 20,
            "hud": 18,
            "hud_bold": 20,
            "text": 16
        }
        
        for key, families in font_families.items():
            font_size = font_sizes[key]
            is_bold = "bold" in key
            
            # Find first available font in list
            loaded = False
            for family in families:
                try:
                    self.fonts[key] = pygame.font.SysFont(family, font_size, bold=is_bold)
                    loaded = True
                    break
                except:
                    continue
            
            # Fallback to system default if all failed
            if not loaded:
                self.fonts[key] = pygame.font.SysFont(None, font_size, bold=is_bold)

    def _register_states(self):
        """Registers FSM state controller handlers."""
        self.state_machine.add_state("menu", MenuState(self))
        self.state_machine.add_state("play", PlayingState(self))
        self.state_machine.add_state("pause", PauseState(self))
        self.state_machine.add_state("settings", SettingsState(self))
        self.state_machine.add_state("highscores", HighScoresState(self))
        self.state_machine.add_state("game_over", GameOverState(self))

    def run(self):
        """Primary Engine Loop executing updates, draws, event handlers, and screen flips."""
        # Start music track loop on launch
        self.sound_manager.play_music()

        while self.running:
            # 1. Fetch and process system events
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
            
            # Delegate event processing to active state panel
            self.state_machine.handle_events(events)

            # 2. Physics & Logic updates
            self.state_machine.update()
            
            # Update screen shake camera tracking
            self.screen_shake.update()

            # 3. Rendering sequence
            # First render active game graphics on virtual double-buffer surface
            self.game_surface.fill(config.COLOR_BG)
            self.state_machine.draw(self.game_surface)
            
            # Draw double-buffered scene onto display, incorporating camera screenshake dx/dy offsets
            self.display_surface.fill((0, 0, 0)) # Fill bottom hardware display with void black
            
            dx, dy = self.screen_shake.get_offset()
            self.display_surface.blit(self.game_surface, (dx, dy))
            
            # Flush graphic updates to screen hardware
            pygame.display.flip()

            # 4. Enforce tick lock to constant 60 FPS
            self.clock.tick(config.FPS)

        # Graceful cleanup
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game_engine = Game()
    game_engine.run()
