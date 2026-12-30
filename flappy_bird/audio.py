"""Procedural in-memory sound effects with graceful fallback when audio is unavailable."""

from __future__ import annotations

import math
import struct

import pygame


def _build_tone_pcm(
    freq_start: float,
    freq_end: float,
    duration: float,
    volume: float = 0.28,
    sample_rate: int = 22050,
    channels: int = 1,
) -> bytes:
    """Generate a swept 16-bit little-endian signed PCM tone."""
    frame_count = max(1, int(sample_rate * duration))
    frames = bytearray()
    phase = 0.0
    for index in range(frame_count):
        progress = index / frame_count
        freq = freq_start + (freq_end - freq_start) * progress
        envelope = (1.0 - progress) ** 1.4
        phase += 2.0 * math.pi * freq / sample_rate
        sample = max(-32768, min(32767, int(math.sin(phase) * envelope * volume * 32767)))
        packed = struct.pack("<h", sample)
        frames.extend(packed * channels)
    return bytes(frames)


class SoundBank:
    """Optional retro SFX player that disables itself cleanly if audio fails to initialize."""

    def __init__(self) -> None:
        self.enabled: bool = True
        self._flap: pygame.mixer.Sound | None = None
        self._score: pygame.mixer.Sound | None = None
        self._hit: pygame.mixer.Sound | None = None
        self._init_mixer()

    def _init_mixer(self) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            info = pygame.mixer.get_init()
            if info is None:
                return
            sample_rate, sample_format, channels = info
            if sample_format != -16:
                return
            self._flap = pygame.mixer.Sound(
                buffer=_build_tone_pcm(420.0, 680.0, 0.09, 0.22, sample_rate=sample_rate, channels=channels)
            )
            self._score = pygame.mixer.Sound(
                buffer=_build_tone_pcm(660.0, 990.0, 0.14, 0.24, sample_rate=sample_rate, channels=channels)
            )
            self._hit = pygame.mixer.Sound(
                buffer=_build_tone_pcm(240.0, 75.0, 0.24, 0.30, sample_rate=sample_rate, channels=channels)
            )
        except (pygame.error, TypeError, ValueError):
            self._flap = None
            self._score = None
            self._hit = None

    def toggle_mute(self) -> None:
        """Toggle mute state."""
        self.enabled = not self.enabled

    def play_flap(self) -> None:
        """Play wing-flap sound if unmuted and available."""
        if self.enabled and self._flap is not None:
            self._flap.play()

    def play_score(self) -> None:
        """Play score chime if unmuted and available."""
        if self.enabled and self._score is not None:
            self._score.play()

    def play_hit(self) -> None:
        """Play collision thud if unmuted and available."""
        if self.enabled and self._hit is not None:
            self._hit.play()
