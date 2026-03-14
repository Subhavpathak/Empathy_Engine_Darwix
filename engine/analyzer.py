"""
Emotion detection: VADER sentiment + keyword/pattern heuristics.
Swappable -- implement the same analyze() interface with a transformer if needed.
"""
import re, nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

try:
    nltk.data.find("sentiment/vader_lexicon.zip")
except LookupError:
    nltk.download("vader_lexicon", quiet=True)


class EmotionAnalyzer:
    def __init__(self):
        self._v = SentimentIntensityAnalyzer()
        self._kw = {
            "surprise": {"wow","whoa","unbelievable","incredible","shocking","no way",
                         "cant believe","can\'t believe","seriously","omg","oh my","insane"},
            "concern":  {"worried","worry","concern","anxious","nervous","unsure",
                         "uncertain","afraid","hesitant","uneasy","not sure","might be"},
            "anger":    {"furious","livid","outrageous","unacceptable","ridiculous",
                         "terrible","horrible","worst","hate","despise","rage","pathetic"},
            "sad":      {"sad","depressed","heartbroken","devastating","loss","grief",
                         "mourning","miss","lonely","hopeless","disappointed","regret",
                         "sorry","unfortunately"},
            "excite":   {"amazing","fantastic","awesome","brilliant","excellent","love",
                         "thrilled","ecstatic","best","perfect","absolutely","extraordinary"},
            "calm":     {"okay","alright","fine","steady","peaceful","relaxed","gentle",
                         "easy","no rush","take your time"},
        }

    def analyze(self, text):
        sc = self._v.polarity_scores(text)
        c = sc["compound"]
        lo = text.lower().strip()

        has_q = "?" in text
        q_words = bool(re.search(r"\b(what|why|how|when|where|who|which|is it|are you|do you|can you)\b", lo))
        is_q = has_q and q_words
        ex = text.count("!")
        caps = len(re.findall(r"[A-Z]{2,}", text)) > 0

        def kw(key):
            return any(w in lo for w in self._kw[key])

        emo, inten = "neutral", 0.5

        if is_q and abs(c) < 0.3:
            emo, inten = "inquisitive", 0.5 + min(ex * 0.1, 0.3)
        elif kw("surprise") and (ex > 0 or caps):
            emo = "surprised"
            inten = min(0.6 + ex * 0.1 + (0.1 if caps else 0), 1.0)
        elif c >= 0.5 and (kw("excite") or ex >= 2 or caps):
            emo, inten = "excited", min(abs(c) + ex * 0.05, 1.0)
        elif c >= 0.2:
            if kw("calm") and ex == 0:
                emo, inten = "calm", 0.4 + c * 0.3
            else:
                emo, inten = "happy", min(c + ex * 0.05, 1.0)
        elif c <= -0.6 and (kw("anger") or caps):
            emo, inten = "angry", min(abs(c) + (0.1 if caps else 0), 1.0)
        elif c <= -0.3 and kw("anger"):
            emo, inten = "frustrated", min(abs(c), 1.0)
        elif c <= -0.2 and kw("sad"):
            emo, inten = "sad", min(abs(c) + 0.1, 1.0)
        elif kw("concern") and c < 0.1:
            emo, inten = "concerned", 0.4 + abs(c) * 0.4
        elif c <= -0.2:
            emo, inten = "frustrated", min(abs(c), 1.0)
        elif -0.2 < c < 0.2:
            if kw("calm"):
                emo, inten = "calm", 0.3
            else:
                emo, inten = "neutral", 0.3

        inten = round(max(0.1, min(1.0, inten)), 2)
        return {"emotion": emo, "intensity": inten, "scores": sc}
