#!/usr/bin/env python3
"""
Create a simple test audio file for testing the stem separator
Generates a 10-second stereo audio file with mixed frequencies
"""

import numpy as np
import soundfile as sf

# Audio parameters
duration = 10  # seconds
sample_rate = 44100

# Time array
t = np.linspace(0, duration, int(sample_rate * duration))

# Create different frequency components to simulate a simple "song"
# Bass line (low frequency)
bass = 0.3 * np.sin(2 * np.pi * 110 * t)  # A2 note

# Mid-range/melody (medium frequency)
melody = 0.2 * np.sin(2 * np.pi * 440 * t)  # A4 note

# High frequency (simulating cymbals or hi-hats)
high = 0.1 * np.sin(2 * np.pi * 880 * t) * (np.sin(8 * np.pi * t) > 0.5)  # Pulsing high frequency

# Mix them together
mono_audio = bass + melody + high

# Create stereo by slightly varying left and right channels
left_channel = mono_audio
right_channel = mono_audio * 0.9  # Slightly different amplitude

# Stack to create stereo
stereo_audio = np.vstack([left_channel, right_channel]).T

# Normalize to prevent clipping
max_val = np.abs(stereo_audio).max()
if max_val > 0:
    stereo_audio = stereo_audio / max_val * 0.9

# Save as WAV file
output_file = 'test_audio.wav'
sf.write(output_file, stereo_audio, sample_rate)

print(f"✓ Created test audio file: {output_file}")
print(f"  Duration: {duration} seconds")
print(f"  Sample rate: {sample_rate} Hz")
print(f"  Channels: 2 (stereo)")
print(f"  Contains: bass (110 Hz), melody (440 Hz), high (880 Hz)")
print(f"\nYou can now test the separator with:")
print(f"  python separate_stems.py {output_file}")
