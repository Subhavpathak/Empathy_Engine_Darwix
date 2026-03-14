#!/usr/bin/env python3
"""CLI entry point. Primary interface is the web UI (python app.py)."""
import argparse
from engine import EmotionAnalyzer, VoiceModulator, SpeechSynthesizer, SSMLBuilder

def run(text, voice="female", verbose=True):
    a = EmotionAnalyzer()
    m = VoiceModulator()
    s = SpeechSynthesizer(voice=voice)
    sb = SSMLBuilder()

    r = a.analyze(text)
    p = m.compute_params(r["emotion"], r["intensity"])
    ssml = sb.build(text, p)
    path = s.synthesize(text, p)

    if verbose:
        d = "-" * 50
        print("\n" + d)
        print("  Input:     " + text)
        print("  Voice:     " + voice)
        print("  Emotion:   " + r["emotion"])
        print("  Intensity: " + str(r["intensity"]))
        print("  Compound:  " + str(r["scores"]["compound"]))
        print(d)
        print("  Rate:      {} wpm".format(p["rate"]))
        print("  Volume:    {}".format(p["volume"]))
        print("  Pitch:     {}".format(p["pitch_offset"]))
        print(d)
        print("  Audio:     " + path)
        print(d + "\n")
    return path

def main():
    parser = argparse.ArgumentParser(description="The Empathy Engine")
    parser.add_argument("--text", "-t", type=str, default=None)
    parser.add_argument("--voice", "-v", choices=["male","female"], default="female")
    parser.add_argument("--quiet", "-q", action="store_true")
    args = parser.parse_args()

    if args.text:
        p = run(args.text, args.voice, not args.quiet)
        if args.quiet: print(p)
    else:
        print("\n  The Empathy Engine -- CLI")
        print("  Type text, or 'quit' to exit. Use --voice male/female.\n")
        while True:
            try:
                t = input("  > ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if not t: continue
            if t.lower() in ("quit","exit","q"): break
            try: run(t, args.voice)
            except Exception as e: print("  Error: " + str(e))
        print("  Bye!")

if __name__ == "__main__":
    main()
