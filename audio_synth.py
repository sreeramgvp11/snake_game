# audio_synth.py
"""
Procedural audio synthesizer for generating high-quality retro sound effects
and background music as standard WAV files on the fly. This ensures the game
runs successfully with rich sound on any system without external dependencies.
"""

import os
import math
import struct
import wave
import random

SAMPLE_RATE = 22050  # 22.05 kHz standard retro sample rate
AMPLITUDE = 12000    # Peak amplitude (prevents clipping/distortion)

def create_sine_wave(freq, t):
    """Generates a sine wave sample."""
    return math.sin(2 * math.pi * freq * t)

def create_square_wave(freq, t, duty=0.5):
    """Generates a square wave sample."""
    val = math.sin(2 * math.pi * freq * t)
    return 1.0 if val >= (duty * 2 - 1) else -1.0

def create_triangle_wave(freq, t):
    """Generates a triangle wave sample."""
    period = 1.0 / freq
    phase = (t % period) / period
    if phase < 0.25:
        return phase * 4
    elif phase < 0.75:
        return 2.0 - phase * 4
    else:
        return phase * 4 - 4.0

def create_noise_sample():
    """Generates a white noise sample."""
    return random.uniform(-1.0, 1.0)

def write_wav(filename, samples):
    """Writes a list of normalized floats (-1.0 to 1.0) to a 16-bit mono WAV file."""
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with wave.open(filename, 'wb') as wav_file:
        # Channels: 1 (mono), Sample width: 2 (16-bit), Frame rate: SAMPLE_RATE
        wav_file.setparams((1, 2, SAMPLE_RATE, len(samples), 'NONE', 'not compressed'))
        
        # Pack float samples to 16-bit signed integers
        packed_data = bytearray()
        for sample in samples:
            # Clamp sample to [-1.0, 1.0] just in case
            clamped = max(-1.0, min(1.0, sample))
            val = int(clamped * AMPLITUDE)
            packed_data.extend(struct.pack('<h', val))
            
        wav_file.writeframes(packed_data)

# --- SFX Sound Generators ---

def generate_eat_sound(filename):
    """Generates a clean classic game-eat 'chirp' (upward frequency sweep)."""
    duration = 0.15  # seconds
    num_samples = int(SAMPLE_RATE * duration)
    samples = []
    
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        # Exponential envelope (decay)
        envelope = (1.0 - (t / duration)) ** 0.5
        # Slide frequency from 250Hz to 750Hz
        freq = 250 + (750 - 250) * (t / duration)
        
        # Mix 80% sine, 20% triangle for clean retro character
        sample = 0.8 * create_sine_wave(freq, t) + 0.2 * create_triangle_wave(freq, t)
        samples.append(sample * envelope)
        
    write_wav(filename, samples)

def generate_gold_sound(filename):
    """Generates a beautiful golden-pickup arpeggio chime (C5 -> E5 -> G5 -> C6)."""
    notes = [523.25, 659.25, 783.99, 1046.50]  # C5, E5, G5, C6
    note_duration = 0.08
    num_samples_per_note = int(SAMPLE_RATE * note_duration)
    samples = []
    
    for note_idx, freq in enumerate(notes):
        for i in range(num_samples_per_note):
            t_note = i / SAMPLE_RATE
            t_total = (note_idx * note_duration) + t_note
            
            # Individual decay envelope per note
            envelope = math.exp(-6 * t_note)
            
            # Sine wave with high-order harmonics for crystal glisten
            sample = (
                1.0 * create_sine_wave(freq, t_note) +
                0.3 * create_sine_wave(freq * 2, t_note) +
                0.1 * create_sine_wave(freq * 3, t_note)
            ) / 1.4
            
            samples.append(sample * envelope)
            
    write_wav(filename, samples)

def generate_poison_sound(filename):
    """Generates a toxic, sliding pitch sound (downward sweep with low vibrato)."""
    duration = 0.4
    num_samples = int(SAMPLE_RATE * duration)
    samples = []
    
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        envelope = math.exp(-4 * t)
        
        # Pitch slide downward from 400Hz to 100Hz
        base_freq = 400 - 300 * (t / duration)
        # 15Hz vibrato (wobble)
        wobble = math.sin(2 * math.pi * 15 * t) * 40
        freq = max(40, base_freq + wobble)
        
        # Heavy square wave for "glitchy" bad feeling
        sample = create_square_wave(freq, t, duty=0.3)
        samples.append(sample * envelope)
        
    write_wav(filename, samples)

def generate_hit_sound(filename):
    """Generates a heavy white-noise crash/explosion with low pitch rumble."""
    duration = 0.5
    num_samples = int(SAMPLE_RATE * duration)
    samples = []
    
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        envelope = (1.0 - (t / duration)) ** 1.5
        
        # High frequency explosion fading to low pitch rumble
        noise = create_noise_sample()
        # Simple dynamic low-pass filter simulation using running average
        # Low freq rumble
        rumble = create_triangle_wave(60 + 40 * (1 - (t / duration)), t)
        
        # Mix noise (explosive crackle) and sub-bass rumble
        sample = 0.7 * noise * envelope + 0.3 * rumble
        samples.append(sample * envelope)
        
    write_wav(filename, samples)

def generate_click_sound(filename):
    """Generates a short, high retro button hover/selection blip."""
    duration = 0.05
    num_samples = int(SAMPLE_RATE * duration)
    samples = []
    
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        envelope = math.exp(-15 * t)
        freq = 880  # A5 note
        
        sample = create_square_wave(freq, t, duty=0.5)
        samples.append(sample * envelope)
        
    write_wav(filename, samples)

# --- BGM Synthesizer ---

def generate_bgm_track(filename):
    """
    Generates a 4-second looping high-quality retro chiptune theme.
    Consists of a driving square-wave bassline in A minor combined with
    a sparkling arpeggiated synth lead.
    """
    duration = 4.0  # seconds
    num_samples = int(SAMPLE_RATE * duration)
    samples = []
    
    # 4 measures (1 second per chord progression)
    # Roots: Am (A, C, E), F (F, A, C), G (G, B, D), Em (E, G, B)
    progression = [
        {"root": 110.00, "scale": [110.0, 130.8, 164.8, 220.0]}, # A2
        {"root": 87.31,  "scale": [87.31, 110.0, 130.8, 174.6]}, # F2
        {"root": 98.00,  "scale": [98.00, 123.5, 146.8, 196.0]}, # G2
        {"root": 82.41,  "scale": [82.41, 98.00, 123.5, 164.8]}  # E2
    ]
    
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        measure = int(t) % 4
        chord = progression[measure]
        
        # Bassline: Pulsing 8th notes (8 pulses per second)
        bass_pulse = int(t * 8) % 2
        bass_freq = chord["root"]
        bass_amp = 0.45 * bass_pulse
        bass_sample = bass_amp * create_square_wave(bass_freq, t, duty=0.3)
        
        # Arpeggiator: 16th notes (16 notes per second)
        arp_step = int(t * 12) % 4
        lead_freq = chord["scale"][arp_step] * 2.0  # Transpose up 1 octave
        
        # Smooth gate envelope for lead notes to give separation
        note_phase = (t * 12) % 1.0
        lead_envelope = math.exp(-3.5 * note_phase)
        lead_sample = 0.35 * lead_envelope * create_sine_wave(lead_freq, t)
        
        # Mix channels
        sample = bass_sample + lead_sample
        samples.append(sample)
        
    write_wav(filename, samples)

# --- Asset Verification & Setup ---

def verify_and_generate_assets(base_dir):
    """
    Checks if synthesized audio files exist in the assets directory.
    If not, automatically generates them.
    """
    audio_dir = os.path.join(base_dir, "assets", "audio")
    os.makedirs(audio_dir, exist_ok=True)
    
    files_to_generate = {
        "eat.wav": generate_eat_sound,
        "eat_gold.wav": generate_gold_sound,
        "poison.wav": generate_poison_sound,
        "hit_wall.wav": generate_hit_sound,
        "click.wav": generate_click_sound,
        "bgm.wav": generate_bgm_track
    }
    
    for filename, generator in files_to_generate.items():
        filepath = os.path.join(audio_dir, filename)
        if not os.path.exists(filepath):
            print(f"Synthesizing {filename}...")
            generator(filepath)
            print(f"Generated {filepath} successfully.")
        else:
            print(f"Found cached sound asset: {filename}")

if __name__ == "__main__":
    # Test local generation when run directly
    verify_and_generate_assets(".")
