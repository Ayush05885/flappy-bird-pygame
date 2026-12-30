"""Procedural in-memory sound effects with graceful headless fallback."""

from __future__ import annotations

import io
import math
import struct
import wave

import pygame


def _build_tone_wav(
    freq_start: float,
    freq_end: float,
    duration: float,
    volume: float = 0.28,
    sample_rate: int = 22050,
) -> bytes:
    """Generate a short swept sine-wave WAV clip in memory."""
    frame_count = max(1, int(sample_rate * duration))
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        frames = bytearray()
        phase = 0.0
        for index in range(frame_count):
            progress = index / frame_count
            freq = freq_start + (freq_end - freq_start) * progress
            envelope = (1.0 - progress) ** 1.4
            phase += 2.0 * math.pi * freq / sample_rate
            sample = int(math.sin(phase) * envelope * volume * 32767)
            frames.extend(struct.pack("<h", max(-32768, min(32767, sample))))
        wav_file.writeframes(bytes(frames))
    return buffer.getvalue()


class SoundBank:
    """Optional retro SFX player that silently disables itself when audio is unavailable."""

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
            self._flap = pygame.mixer.Sound(io.BytesIO(_build_tone_wav(420.0, 680.0, 0.09, 0.22)))
            self._score = pygame.mixer.Sound(io.BytesIO(_build_tone_wav(660.0, 990.0, 0.14, 0.24)))
            self._hit = pygame.mixer.Sound(io.BytesIO(_build_tone_wav(240.0, 75.0, 0.24, 0.30)))
        except pygame.error:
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
