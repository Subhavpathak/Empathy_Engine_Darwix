"""
Audio synthesis with REAL emotion.

Pipeline:
  1. gTTS generates high-quality base speech (mp3)
  2. pydub loads it and applies:
     - Pitch shifting (semitone offset via frame-rate trick)
     - Speed change (faster for excited, slower for sad)
     - Volume adjustment (louder for angry, softer for sad)
     - Fade effects (fade-in/out for melancholy, punch for surprise)
  3. All effects are scaled by emotion intensity
  4. Output as .wav

Requires: ffmpeg installed on the system (for mp3 decoding).
"""
import os, io, uuid
from gtts import gTTS
from pydub import AudioSegment
from config import OUTPUT_DIR, AUDIO_PROFILES, VOICE_PRESETS


class SpeechSynthesizer:

    def __init__(self, voice="female"):
        preset = VOICE_PRESETS.get(voice, VOICE_PRESETS["female"])
        self.base_pitch = preset["base_pitch_st"]
        self.tld = preset["tld"]

    def synthesize(self, text, params, filename=None):
        emotion = params.get("emotion", "neutral")
        intensity = params.get("intensity", 0.5)
        profile = AUDIO_PROFILES.get(emotion, AUDIO_PROFILES["neutral"])

        # step 1: generate base speech with gTTS
        tts = gTTS(text=text, lang="en", slow=profile["slow_tts"], tld=self.tld)
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        buf.seek(0)

        audio = AudioSegment.from_mp3(buf)
        orig_rate = audio.frame_rate

        # step 2: pitch shift (scaled by intensity)
        target_st = profile["pitch_st"] * intensity + self.base_pitch
        if abs(target_st) > 0.2:
            new_rate = int(orig_rate * (2.0 ** (target_st / 12.0)))
            audio = audio._spawn(audio.raw_data, overrides={"frame_rate": new_rate})
            audio = audio.set_frame_rate(orig_rate)

        # step 3: speed change (scaled by intensity)
        target_speed = 1.0 + (profile["speed"] - 1.0) * intensity
        if abs(target_speed - 1.0) > 0.03:
            new_rate = int(audio.frame_rate * target_speed)
            audio = audio._spawn(audio.raw_data, overrides={"frame_rate": new_rate})
            audio = audio.set_frame_rate(orig_rate)

        # step 4: volume adjustment (scaled by intensity)
        target_db = profile["vol_db"] * intensity
        audio = audio + target_db

        # step 5: emotion-specific audio effects
        audio = self._apply_effects(audio, emotion, intensity)

        # step 6: export
        if filename is None:
            filename = "empathy_" + uuid.uuid4().hex[:8] + ".wav"
        outpath = os.path.join(OUTPUT_DIR, filename)
        audio.export(outpath, format="wav")
        return outpath

    def _apply_effects(self, audio, emotion, intensity):
        dur = len(audio)
        if emotion == "sad":
            # gentle fade in/out for melancholy feel
            fade = min(int(dur * 0.12 * intensity), 800)
            if fade > 50:
                audio = audio.fade_in(fade).fade_out(fade)
        elif emotion == "angry":
            # hard attack - very short fade in
            audio = audio.fade_in(20)
        elif emotion in ("surprised", "excited"):
            # punchy start
            audio = audio.fade_in(30)
        elif emotion == "calm":
            # soft edges
            fade = min(int(dur * 0.08), 400)
            if fade > 50:
                audio = audio.fade_in(fade).fade_out(fade)
        return audio
