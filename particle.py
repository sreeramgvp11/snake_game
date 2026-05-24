# particle.py
"""
Visual effects engine for handling customizable particle bursts and screen-shake triggers.
Enriches the game experience with rich animations, glowing explosions, and impact responses.
"""

import pygame
import random
import math

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        
        # Random vector velocity (polar speed/angle distribution)
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 7)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        
        # Friction/Drag
        self.drag = 0.92
        
        # Size and life duration
        self.size = random.uniform(4.0, 7.0)
        self.life = 1.0  # Normalized: 1.0 (spawn) to 0.0 (death)
        self.decay = random.uniform(0.03, 0.06)

    def update(self):
        """Updates particle mechanics: velocity, position, friction, size, and lifetime."""
        self.x += self.vx
        self.y += self.vy
        self.vx *= self.drag
        self.vy *= self.drag
        self.size = max(0.5, self.size - 0.15)
        self.life = max(0.0, self.life - self.decay)

    def draw(self, surface):
        """Draws the glowing particle on the specified surface with fading transparency."""
        if self.life <= 0:
            return
            
        # Draw a solid circle fading over time (creating a premium glow)
        alpha = int(self.life * 255)
        
        # Since Pygame doesn't support alpha values directly on standard draw.circle
        # for a hardware-accelerated target, we can create a temporary surface
        # for drawing high-performance glow overlays.
        glow_size = int(self.size * 3)
        glow_surf = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
        
        # Radial gradient soft halo
        for r in range(glow_size, 0, -2):
            g_alpha = int((1.0 - (r / glow_size)) * alpha * 0.4)
            pygame.draw.circle(glow_surf, (self.color[0], self.color[1], self.color[2], g_alpha), (glow_size, glow_size), r)
            
        # Core solid spark
        pygame.draw.circle(glow_surf, (255, 255, 255, alpha), (glow_size, glow_size), int(self.size))
        
        # Blit centered at position
        surface.blit(glow_surf, (int(self.x - glow_size), int(self.y - glow_size)))


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def spawn_burst(self, x, y, color, count=15):
        """Spawns a burst of colorful particles at the given coordinate."""
        for _ in range(count):
            self.particles.append(Particle(x, y, color))

    def update(self):
        """Updates all active particles and removes dead ones."""
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]

    def draw(self, surface):
        """Draws all active particles."""
        for p in self.particles:
            p.draw(surface)


class ScreenShake:
    def __init__(self):
        self.amplitude = 0.0
        self.duration = 0.0
        self.decay = 0.88  # Dampening coefficient per frame
        self.dx = 0.0
        self.dy = 0.0

    def trigger(self, amplitude, duration):
        """Triggers a screen shake with specified intensity (amplitude) and duration."""
        self.amplitude = amplitude
        self.duration = duration

    def update(self):
        """Updates the shake offset with high-frequency noise that decays exponentially."""
        if self.duration > 0 and self.amplitude > 0.5:
            # Generate high frequency displacement vector
            self.dx = random.uniform(-self.amplitude, self.amplitude)
            self.dy = random.uniform(-self.amplitude, self.amplitude)
            
            # Dampen properties
            self.amplitude *= self.decay
            self.duration -= 1
        else:
            self.dx = 0.0
            self.dy = 0.0
            self.amplitude = 0.0
            self.duration = 0.0

    def get_offset(self):
        """Returns the current shake offset tuple (dx, dy)."""
        return int(self.dx), int(self.dy)
