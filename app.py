"""
Web server -- the primary interface.
Run: python app.py
Open: http://localhost:8000
"""
import os, json
from fastapi import FastAPI, Request, Query
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from engine import EmotionAnalyzer, VoiceModulator, SpeechSynthesizer, SSMLBuilder
from config import OUTPUT_DIR, EMOTION_META

app = FastAPI(title="Empathy Engine", version="2.0.0")
sdir = os.path.join(os.path.dirname(__file__), "static")
tdir = os.path.join(os.path.dirname(__file__), "templates")
app.mount("/static", StaticFiles(directory=sdir), name="static")
tpl = Jinja2Templates(directory=tdir)

analyzer = EmotionAnalyzer()
modulator = VoiceModulator()
ssml_builder = SSMLBuilder()
# synthesizers cached per voice gender
_synths = {}

def get_synth(voice):
    if voice not in _synths:
        _synths[voice] = SpeechSynthesizer(voice=voice)
    return _synths[voice]

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return tpl.TemplateResponse("index.html", {
        "request": request,
        "emotion_meta_json": json.dumps(EMOTION_META),
    })

@app.post("/api/synthesize")
async def synthesize(request: Request):
    body = await request.json()
    text = body.get("text", "").strip()
    voice = body.get("voice", "female")
    if voice not in ("male","female"): voice = "female"
    if not text:
        return JSONResponse({"error": "No text provided"}, status_code=400)
    if len(text) > 2000:
        return JSONResponse({"error": "Text too long"}, status_code=400)

    r = analyzer.analyze(text)
    p = modulator.compute_params(r["emotion"], r["intensity"])
    ssml = ssml_builder.build(text, p)
    synth = get_synth(voice)
    filepath = synth.synthesize(text, p)

    resp = FileResponse(filepath, media_type="audio/wav",
                        filename=os.path.basename(filepath))
    resp.headers["X-Emotion"] = r["emotion"]
    resp.headers["X-Intensity"] = str(r["intensity"])
    resp.headers["X-Rate"] = str(p["rate"])
    resp.headers["X-Volume"] = str(p["volume"])
    resp.headers["X-Pitch-Offset"] = str(p["pitch_offset"])
    resp.headers["X-Compound"] = str(r["scores"]["compound"])
    resp.headers["X-Pos"] = str(r["scores"]["pos"])
    resp.headers["X-Neg"] = str(r["scores"]["neg"])
    resp.headers["X-Neu"] = str(r["scores"]["neu"])
    resp.headers["X-SSML"] = ssml.replace("\n", " ")
    resp.headers["Access-Control-Expose-Headers"] = (
        "X-Emotion,X-Intensity,X-Rate,X-Volume,X-Pitch-Offset,"
        "X-SSML,X-Compound,X-Pos,X-Neg,X-Neu")
    return resp

@app.get("/api/analyze")
async def analyze_only(text: str = Query(..., min_length=1, max_length=2000)):
    r = analyzer.analyze(text)
    p = modulator.compute_params(r["emotion"], r["intensity"])
    ssml = ssml_builder.build(text, p)
    return {"text": text, "emotion": r["emotion"], "intensity": r["intensity"],
            "sentiment_scores": r["scores"],
            "voice_params": {"rate":p["rate"],"volume":p["volume"],"pitch_offset":p["pitch_offset"]},
            "ssml": ssml}

if __name__ == "__main__":
    import uvicorn
    print("\n  Empathy Engine v2")
    print("  Open http://localhost:8000\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)
