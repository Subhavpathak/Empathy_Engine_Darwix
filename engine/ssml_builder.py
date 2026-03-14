"""SSML markup generator for cloud TTS engines."""
import re

class SSMLBuilder:
    _CONTOUR = {
        "happy":       "(0%,+5%) (50%,+10%) (100%,+5%)",
        "excited":     "(0%,+10%) (30%,+20%) (80%,+15%) (100%,+10%)",
        "calm":        "(0%,+0%) (50%,-3%) (100%,+0%)",
        "neutral":     None,
        "concerned":   "(0%,+0%) (50%,-5%) (100%,-8%)",
        "frustrated":  "(0%,+5%) (50%,+12%) (100%,+5%)",
        "angry":       "(0%,+10%) (40%,+18%) (100%,+8%)",
        "sad":         "(0%,-5%) (50%,-12%) (100%,-8%)",
        "surprised":   "(0%,+15%) (30%,+25%) (60%,+10%) (100%,+5%)",
        "inquisitive": "(0%,+0%) (70%,+5%) (100%,+15%)",
    }

    def build(self, text, params):
        emo = params.get("emotion", "neutral")
        rate = params.get("rate", 175)
        vol = params.get("volume", 0.85)
        po = params.get("pitch_offset", 0)

        rp = round((rate / 175 - 1) * 100)
        rs = "{:+d}%".format(rp) if rp else "default"
        ps = round(po / 10, 1)
        pstr = "{:+.1f}st".format(ps) if ps else "default"
        vs = "loud" if vol >= 0.9 else ("medium" if vol >= 0.75 else ("soft" if vol >= 0.55 else "x-soft"))

        parts = ["<speak>"]
        pa = []
        if rs != "default": pa.append('rate="{}"'.format(rs))
        if pstr != "default": pa.append('pitch="{}"'.format(pstr))
        pa.append('volume="{}"'.format(vs))
        ct = self._CONTOUR.get(emo)
        if ct: pa.append('contour="{}"'.format(ct))
        parts.append("  <prosody {}>".format(" ".join(pa)))

        for s in re.split(r"(?<=[.!?])\s+", text):
            s = s.strip()
            if not s: continue
            if s.endswith("!"):
                parts.append('    <emphasis level="strong">{}</emphasis>'.format(s))
            elif s.endswith("?"):
                parts.append('    <emphasis level="moderate">{}</emphasis>'.format(s))
            else:
                parts.append("    {}".format(s))
        parts.append("  </prosody>")
        parts.append("</speak>")
        return "\n".join(parts)
