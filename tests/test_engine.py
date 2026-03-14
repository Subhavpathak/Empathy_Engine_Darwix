"""Run: python -m pytest tests/ -v"""
import pytest, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.analyzer import EmotionAnalyzer
from engine.modulator import VoiceModulator
from engine.ssml_builder import SSMLBuilder
from config import RATE_MIN, RATE_MAX, VOLUME_MIN, VOLUME_MAX

@pytest.fixture
def analyzer(): return EmotionAnalyzer()
@pytest.fixture
def modulator(): return VoiceModulator()
@pytest.fixture
def ssml(): return SSMLBuilder()

class TestAnalyzer:
    def test_happy(self, analyzer):
        r = analyzer.analyze("I'm so happy today!")
        assert r["emotion"] in ("happy","excited")
    def test_angry(self, analyzer):
        r = analyzer.analyze("This is terrible and I hate it.")
        assert r["emotion"] in ("angry","frustrated")
    def test_neutral(self, analyzer):
        r = analyzer.analyze("The meeting is at 3pm.")
        assert r["emotion"] in ("neutral","calm")
    def test_question(self, analyzer):
        assert analyzer.analyze("How does this work?")["emotion"] == "inquisitive"
    def test_surprise(self, analyzer):
        assert analyzer.analyze("Wow, I can't believe this happened!")["emotion"] == "surprised"
    def test_concern(self, analyzer):
        assert analyzer.analyze("I'm a bit worried about the deadline.")["emotion"] == "concerned"
    def test_sad(self, analyzer):
        r = analyzer.analyze("I really miss the old days, it's so sad.")
        assert r["emotion"] == "sad"
    def test_excited_caps(self, analyzer):
        r = analyzer.analyze("THIS IS AMAZING!!!")
        assert r["emotion"] == "excited"
        assert r["intensity"] > 0.7
    def test_intensity_scaling(self, analyzer):
        m = analyzer.analyze("That's nice.")
        s = analyzer.analyze("That's absolutely AMAZING and WONDERFUL!!!")
        assert s["intensity"] >= m["intensity"]
    def test_keys(self, analyzer):
        r = analyzer.analyze("hello")
        assert all(k in r for k in ("emotion","intensity","scores"))
    def test_bounds(self, analyzer):
        for t in ["ok","AAAARGH!!!","hmm","I LOVE THIS!!!!","whatever","worst day ever"]:
            assert 0.1 <= analyzer.analyze(t)["intensity"] <= 1.0

class TestModulator:
    def test_neutral_baseline(self, modulator):
        p = modulator.compute_params("neutral", 0.5)
        assert p["rate"] == 175 and p["volume"] == 0.85
    def test_happy_faster(self, modulator):
        assert modulator.compute_params("happy", 0.8)["rate"] > 175
    def test_sad_slower(self, modulator):
        assert modulator.compute_params("sad", 0.8)["rate"] < 175
    def test_angry_louder(self, modulator):
        assert modulator.compute_params("angry", 0.9)["volume"] > 0.85
    def test_clamped(self, modulator):
        p = modulator.compute_params("excited", 1.0)
        assert RATE_MIN <= p["rate"] <= RATE_MAX
    def test_unknown_fallback(self, modulator):
        assert modulator.compute_params("xyz", 0.5)["rate"] == 175

class TestSSML:
    def test_speak_tags(self, ssml):
        r = ssml.build("Hi.", {"emotion":"neutral","rate":175,"volume":0.85,"pitch_offset":0})
        assert r.startswith("<speak>") and r.strip().endswith("</speak>")
    def test_prosody(self, ssml):
        r = ssml.build("Yay!", {"emotion":"happy","rate":190,"volume":0.9,"pitch_offset":24})
        assert "<prosody" in r
    def test_emphasis(self, ssml):
        r = ssml.build("Wow!", {"emotion":"surprised","rate":200,"volume":0.92,"pitch_offset":40})
        assert "emphasis" in r

class TestIntegration:
    def test_pipeline(self, analyzer, modulator, ssml):
        a = analyzer.analyze("We won the contract!")
        p = modulator.compute_params(a["emotion"], a["intensity"])
        s = ssml.build("We won!", p)
        assert a["emotion"] in ("happy","excited","surprised","calm","neutral",
                                 "concerned","frustrated","angry","sad","inquisitive")
        assert "<speak>" in s
