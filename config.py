import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# baseline display values
DEFAULT_RATE = 175
DEFAULT_VOLUME = 0.85

# audio processing profiles per emotion
# pitch_st  = semitone shift (negative = deeper, positive = higher)
# speed     = playback speed multiplier
# vol_db    = volume offset in decibels
# slow_tts  = use gTTS slow mode for base generation
AUDIO_PROFILES = {
    "happy":       {"pitch_st": 2.5,  "speed": 1.12, "vol_db": 2,  "slow_tts": False},
    "excited":     {"pitch_st": 4.0,  "speed": 1.22, "vol_db": 4,  "slow_tts": False},
    "calm":        {"pitch_st": -1.0, "speed": 0.88, "vol_db": -2, "slow_tts": True},
    "neutral":     {"pitch_st": 0,    "speed": 1.0,  "vol_db": 0,  "slow_tts": False},
    "concerned":   {"pitch_st": -1.5, "speed": 0.90, "vol_db": -1, "slow_tts": False},
    "frustrated":  {"pitch_st": 1.0,  "speed": 1.10, "vol_db": 3,  "slow_tts": False},
    "angry":       {"pitch_st": -1.5, "speed": 1.15, "vol_db": 6,  "slow_tts": False},
    "sad":         {"pitch_st": -3.5, "speed": 0.78, "vol_db": -5, "slow_tts": True},
    "surprised":   {"pitch_st": 5.0,  "speed": 1.18, "vol_db": 3,  "slow_tts": False},
    "inquisitive": {"pitch_st": 1.5,  "speed": 0.95, "vol_db": 0,  "slow_tts": False},
}

# voice gender presets: base pitch offset + gTTS accent
VOICE_PRESETS = {
    "female": {"base_pitch_st": 0,  "tld": "com"},
    "male":   {"base_pitch_st": -5, "tld": "co.uk"},
}

# display-only profiles (for the UI parameter cards)
DISPLAY_PROFILES = {
    "happy":       {"rate": 15,  "pitch": 30,  "volume": 0.05},
    "excited":     {"rate": 30,  "pitch": 50,  "volume": 0.10},
    "calm":        {"rate": -20, "pitch": -10, "volume": -0.05},
    "neutral":     {"rate": 0,   "pitch": 0,   "volume": 0.0},
    "concerned":   {"rate": -10, "pitch": -15, "volume": -0.02},
    "frustrated":  {"rate": 10,  "pitch": 20,  "volume": 0.08},
    "angry":       {"rate": 20,  "pitch": 35,  "volume": 0.12},
    "sad":         {"rate": -25, "pitch": -30, "volume": -0.10},
    "surprised":   {"rate": 25,  "pitch": 45,  "volume": 0.07},
    "inquisitive": {"rate": -5,  "pitch": 20,  "volume": 0.0},
}

RATE_MIN, RATE_MAX = 100, 260
VOLUME_MIN, VOLUME_MAX = 0.4, 1.0

EMOTION_META = {
    "happy":       {"emoji": "\U0001f60a", "color": "#4ade80", "bg": "#122b1a"},
    "excited":     {"emoji": "\U0001f389", "color": "#fb923c", "bg": "#2b1f12"},
    "calm":        {"emoji": "\U0001f60c", "color": "#7dd3fc", "bg": "#12202b"},
    "neutral":     {"emoji": "\U0001f610", "color": "#aaaaaa", "bg": "#1e1e28"},
    "concerned":   {"emoji": "\U0001f61f", "color": "#d4b83e", "bg": "#2b2812"},
    "frustrated":  {"emoji": "\U0001f624", "color": "#f87171", "bg": "#2b1212"},
    "angry":       {"emoji": "\U0001f621", "color": "#ef4444", "bg": "#2b0e0e"},
    "sad":         {"emoji": "\U0001f622", "color": "#818cf8", "bg": "#14142b"},
    "surprised":   {"emoji": "\U0001f632", "color": "#c084fc", "bg": "#20122b"},
    "inquisitive": {"emoji": "\U0001f914", "color": "#5eead4", "bg": "#122b25"},
}
