(function() {
"use strict";

var inp    = document.getElementById("textInput");
var cnt    = document.getElementById("charCnt");
var btn    = document.getElementById("synthBtn");
var rCard  = document.getElementById("resultCard");
var player = document.getElementById("audioPlayer");
var canvas = document.getElementById("waveCanvas");
var ctx    = canvas.getContext("2d");
var voice  = "female";
var hist   = [];
var audioCtx, analyser, source, animId;

// voice toggle
document.querySelectorAll(".vt-btn").forEach(function(b) {
    b.addEventListener("click", function() {
        document.querySelectorAll(".vt-btn").forEach(function(x){x.classList.remove("active")});
        b.classList.add("active");
        voice = b.getAttribute("data-v");
    });
});

// char count
inp.addEventListener("input", function() {
    cnt.textContent = inp.value.length + " / 2000";
});

// enter to submit
inp.addEventListener("keydown", function(e) {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); go(); }
});

btn.addEventListener("click", go);

// chips
document.querySelectorAll(".chip").forEach(function(c) {
    c.addEventListener("click", function() {
        inp.value = c.textContent;
        cnt.textContent = inp.value.length + " / 2000";
        go();
    });
});

function go() {
    var text = inp.value.trim();
    if (!text) return;
    btn.disabled = true;
    btn.innerHTML = '<span class="btn-play">&#9203;</span> Processing...';

    fetch("/api/synthesize", {
        method: "POST",
        headers: {"Content-Type":"application/json"},
        body: JSON.stringify({text: text, voice: voice})
    })
    .then(function(r) {
        if (!r.ok) return r.json().then(function(e){throw new Error(e.error)});
        var h = r.headers;
        var emo      = h.get("X-Emotion") || "neutral";
        var inten    = parseFloat(h.get("X-Intensity")||"0.5");
        var rate     = h.get("X-Rate")||"175";
        var vol      = h.get("X-Volume")||"0.85";
        var pitch    = h.get("X-Pitch-Offset")||"0";
        var compound = parseFloat(h.get("X-Compound")||"0");
        var pos      = parseFloat(h.get("X-Pos")||"0");
        var neg      = parseFloat(h.get("X-Neg")||"0");
        var neu      = parseFloat(h.get("X-Neu")||"0");
        var ssml     = h.get("X-SSML")||"";

        updateUI(emo, inten, rate, vol, pitch, compound, pos, neg, neu, ssml, text);
        return r.blob();
    })
    .then(function(blob) {
        if (!blob) return;
        var url = URL.createObjectURL(blob);
        player.src = url;
        rCard.style.display = "block";
        rCard.scrollIntoView({behavior:"smooth", block:"nearest"});
        player.play().catch(function(){});
        startWaveform();
    })
    .catch(function(e) {
        alert(e.message || "Server error");
    })
    .finally(function() {
        btn.disabled = false;
        btn.innerHTML = '<span class="btn-play">&#9654;</span> Synthesize';
    });
}

function updateUI(emo, inten, rate, vol, pitch, compound, pos, neg, neu, ssml, text) {
    var m = EMOTION_META[emo] || EMOTION_META["neutral"];

    // background glow color shift
    var glow = document.getElementById("bgGlow");
    glow.style.background = "radial-gradient(ellipse at 30% 20%," + m.color + "11 0%,transparent 60%),"
        + "radial-gradient(ellipse at 70% 80%,rgba(80,200,200,0.04) 0%,transparent 60%)";

    // emotion banner
    document.getElementById("emoEmoji").textContent = m.emoji;
    var nm = document.getElementById("emoName");
    nm.textContent = emo.toUpperCase();
    nm.style.color = m.color;
    document.getElementById("emoBanner").style.background = m.bg;

    var pct = Math.round(inten * 100);
    var fill = document.getElementById("emoBarFill");
    fill.style.width = pct + "%";
    fill.style.background = m.color;
    document.getElementById("emoBarPct").textContent = pct + "%";
    document.getElementById("emoBarPct").style.color = m.color;

    // params
    document.getElementById("pRate").textContent = rate;
    document.getElementById("pVol").textContent = vol;
    document.getElementById("pPitch").textContent = pitch;

    // sentiment
    document.getElementById("bPos").style.width = (pos*100)+"%";
    document.getElementById("vPos").textContent = pos.toFixed(2);
    document.getElementById("bNeu").style.width = (neu*100)+"%";
    document.getElementById("vNeu").textContent = neu.toFixed(2);
    document.getElementById("bNeg").style.width = (neg*100)+"%";
    document.getElementById("vNeg").textContent = neg.toFixed(2);
    document.getElementById("compDot").style.left = ((compound+1)/2*100)+"%";
    document.getElementById("vComp").textContent = compound.toFixed(3);

    // ssml
    document.getElementById("ssmlPre").textContent = ssml;

    // history
    hist.unshift({text:text, emo:emo, meta:m});
    if (hist.length > 8) hist.pop();
    renderHistory();

    // re-trigger emoji animation
    var emoEl = document.getElementById("emoEmoji");
    emoEl.style.animation = "none";
    void emoEl.offsetHeight;
    emoEl.style.animation = "emoPopIn .4s ease";
}

function renderHistory() {
    var sec = document.getElementById("histSection");
    var list = document.getElementById("histList");
    sec.style.display = "block";
    list.innerHTML = "";
    hist.forEach(function(h) {
        var d = document.createElement("div");
        d.className = "hist-item";
        d.innerHTML = '<span class="hi-emoji">' + h.meta.emoji + '</span>'
            + '<span class="hi-text">' + esc(h.text) + '</span>'
            + '<span class="hi-tag" style="background:'+h.meta.bg+';color:'+h.meta.color+'">' + h.emo + '</span>';
        d.addEventListener("click", (function(t){return function(){
            inp.value=t; cnt.textContent=t.length+" / 2000"; go();
        }})(h.text));
        list.appendChild(d);
    });
}

// ── waveform visualizer ──
function startWaveform() {
    if (!audioCtx) {
        audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        analyser = audioCtx.createAnalyser();
        analyser.fftSize = 256;
        source = audioCtx.createMediaElementSource(player);
        source.connect(analyser);
        analyser.connect(audioCtx.destination);
    }
    if (audioCtx.state === "suspended") audioCtx.resume();
    drawWave();
}

function drawWave() {
    if (animId) cancelAnimationFrame(animId);
    var bufLen = analyser.frequencyBinCount;
    var data = new Uint8Array(bufLen);
    var w = canvas.width, h = canvas.height;

    function frame() {
        animId = requestAnimationFrame(frame);
        analyser.getByteFrequencyData(data);
        ctx.clearRect(0, 0, w, h);

        var barW = (w / bufLen) * 2.5;
        var x = 0;
        for (var i = 0; i < bufLen; i++) {
            var v = data[i] / 255;
            var barH = v * h * 0.85;
            var grad = ctx.createLinearGradient(0, h, 0, h - barH);
            grad.addColorStop(0, "rgba(124,92,252,0.1)");
            grad.addColorStop(1, "rgba(124,92,252,0.7)");
            ctx.fillStyle = grad;
            ctx.fillRect(x, h - barH, barW - 1, barH);
            x += barW;
            if (x > w) break;
        }
    }
    frame();
    player.addEventListener("ended", function onEnd() {
        cancelAnimationFrame(animId);
        ctx.clearRect(0, 0, w, h);
        player.removeEventListener("ended", onEnd);
    });
}

function esc(s) {
    var d = document.createElement("div");
    d.appendChild(document.createTextNode(s));
    return d.innerHTML;
}

})();
