"""
Computes display-friendly voice parameters from emotion + intensity.
The actual audio manipulation is handled in synthesizer.py using AUDIO_PROFILES.
"""
from config import DEFAULT_RATE, DEFAULT_VOLUME, DISPLAY_PROFILES
from config import RATE_MIN, RATE_MAX, VOLUME_MIN, VOLUME_MAX


class VoiceModulator:
    def __init__(self):
        self.base_rate = DEFAULT_RATE
        self.base_vol = DEFAULT_VOLUME

    def compute_params(self, emotion, intensity):
        p = DISPLAY_PROFILES.get(emotion, DISPLAY_PROFILES["neutral"])
        rate = int(max(RATE_MIN, min(RATE_MAX, self.base_rate + p["rate"] * intensity)))
        vol = round(max(VOLUME_MIN, min(VOLUME_MAX, self.base_vol + p["volume"] * intensity)), 2)
        pitch = round(p["pitch"] * intensity, 1)
        return {"rate": rate, "volume": vol, "pitch_offset": pitch,
                "emotion": emotion, "intensity": round(intensity, 2)}
