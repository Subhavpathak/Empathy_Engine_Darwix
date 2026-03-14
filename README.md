# The Empathy Engine v2

Emotion-aware text-to-speech that actually **sounds** different for each emotion. Sad text sounds slow, deep, and heavy. Happy text sounds bright and cheerful. Angry text is loud and punchy.

## How it works

1. **Emotion Detection** -- VADER sentiment analysis + keyword heuristics classify text into 10 emotions with intensity scoring
2. **Audio Synthesis** -- gTTS generates high-quality base speech, then pydub applies real audio manipulation:
   - **Pitch shifting** (deeper for sad/angry, higher for happy/surprised)
   - **Speed control** (slower for sad/calm, faster for excited/angry)
   - **Volume adjustment** (louder for angry/excited, softer for sad/calm)
   - **Fade effects** (gentle fades for melancholy, punchy attack for surprise)
3. **Intensity scaling** -- all effects scale with how strong the emotion is detected
4. **Male/Female voice** -- toggle between voice genders in the UI

## Quick start

### Prerequisites

- **Python 3.8+**
- **ffmpeg** (required by pydub for audio processing)

Install ffmpeg:
```bash
# Windows
winget install ffmpeg
# or download from https://ffmpeg.org/download.html and add to PATH

# Mac
brew install ffmpeg

# Linux
sudo apt install ffmpeg
```

### Setup

```bash
cd empathy-engine

python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
```

### Run the Web UI (primary interface)

```bash
python app.py
```

Open **http://localhost:8000** in your browser.

### Run CLI (secondary)

```bash
python main.py --text "I'm so excited!" --voice female
python main.py   # interactive mode
```

## Project structure

```
empathy-engine/
|-- app.py                 # FastAPI web server (primary)
|-- main.py                # CLI entry point
|-- config.py              # All configuration, profiles, presets
|-- engine/
|   |-- analyzer.py        # Emotion detection (VADER + heuristics)
|   |-- modulator.py       # Display parameter computation
|   |-- synthesizer.py     # gTTS + pydub audio processing
|   |-- ssml_builder.py    # SSML markup generation
|-- templates/
|   |-- index.html         # Web UI
|-- static/
|   |-- style.css          # Styling
|   |-- app.js             # Frontend logic + waveform visualizer
|-- tests/
|   |-- test_engine.py     # Unit tests
|-- output/                # Generated .wav files
```

## Supported emotions (10 categories)

| Emotion | Voice effect | Trigger |
|---|---|---|
| Happy | Brighter pitch, slightly faster, bit louder | Positive sentiment, upbeat words |
| Excited | High pitch, fast, loud | Strong positive, exclamation marks, caps |
| Calm | Slightly deeper, slower, softer | Mild positive/neutral, gentle words |
| Neutral | Baseline voice | No strong signals |
| Concerned | Slightly deeper, slower | Worry words + mild negative |
| Frustrated | Slightly higher, faster, louder | Moderate negative, complaint words |
| Angry | Deeper pitch, faster, much louder, hard attack | Strong negative, aggression |
| Sad | Much deeper, much slower, quiet, gentle fades | Loss/disappointment words |
| Surprised | Very high pitch, faster, louder, punchy | Surprise words + exclamation |
| Inquisitive | Slightly higher, bit slower | Question patterns |

## Web UI features

- Voice gender toggle (male/female)
- Real-time audio waveform visualizer (Web Audio API)
- Animated emotion display with emoji and color coding
- Sentiment breakdown bars (positive/neutral/negative)
- Compound score slider
- Voice parameter cards
- SSML output viewer
- Analysis history with click-to-replay
- Responsive dark glass-morphism design

## API

| Method | Path | Description |
|---|---|---|
| GET | `/` | Web UI |
| POST | `/api/synthesize` | Generate audio (accepts `text` and `voice`) |
| GET | `/api/analyze?text=...` | Analysis only, returns JSON |

## Tests

```bash
python -m pytest tests/ -v
```

## Design decisions

**Why gTTS + pydub instead of pyttsx3?** pyttsx3 uses system TTS which sounds completely robotic with no real pitch/speed control on most platforms. gTTS produces natural-sounding speech via Google's engine, and pydub gives us actual audio-level manipulation -- pitch shifting, speed change, volume, fades. The difference is night and day.

**Why VADER?** Fast, no GPU, no model download, handles informal text well. The analyzer is swappable -- plug in a transformer classifier later if needed.

**Why not a cloud API like ElevenLabs?** No API keys required, works offline (after gTTS generates the base), free, no rate limits. The audio manipulation approach demonstrates the core concept without vendor lock-in.
