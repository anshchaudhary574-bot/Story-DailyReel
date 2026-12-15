"""Voice for each scene + word-by-word caption timings.

Main:   Azure Speech (Hindi neural voice, gives exact timing of every spoken word)
Backup: Kokoro (free, offline) if Azure fails - word timings are estimated

Output in voice/:
  scene_1.wav ... scene_N.wav     one clip per scene
  voice_full.wav                  all scenes joined (with short pauses)
  timings.json                    per scene: duration, start time, and Roman caption words with start/end
"""
import os, json, wave, re, subprocess, sys
import numpy as np

SR = 24000
GAP = 0.30                      # pause between scenes (seconds)
DEFAULT_VOICE = os.environ.get("AZURE_VOICE", "hi-IN-MadhurNeural")
RATE = os.environ.get("VOICE_RATE", "+8%")

# ---------------- Azure ----------------
def _azure_config(voice):
    import azure.cognitiveservices.speech as sdk
    key, region = os.environ.get("AZURE_SPEECH_KEY"), os.environ.get("AZURE_SPEECH_REGION")
    if not key or not region: raise RuntimeError("AZURE_SPEECH_KEY / AZURE_SPEECH_REGION not set")
    cfg = sdk.SpeechConfig(subscription=key, region=region.strip().lower())
    cfg.set_speech_synthesis_output_format(sdk.SpeechSynthesisOutputFormat.Riff24Khz16BitMonoPcm)
    cfg.speech_synthesis_voice_name = voice
    return sdk, cfg

def _ssml(text, voice, rate):
    text = text.replace("&", " और ").replace("<", " ").replace(">", " ")
    return (f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="hi-IN">'
            f'<voice name="{voice}"><prosody rate="{rate}">{text}</prosody></voice></speak>')

def azure_say(text, path, voice=DEFAULT_VOICE, rate=RATE):
    """Synthesize text to path. Returns list of spoken words with (start, end) seconds."""
    sdk, cfg = _azure_config(voice)
    audio = sdk.audio.AudioOutputConfig(filename=path)
    synth = sdk.SpeechSynthesizer(speech_config=cfg, audio_config=audio)
    words = []
    def on_word(evt):
        if getattr(evt, "boundary_type", None) is not None and "Word" not in str(evt.boundary_type): return
        st = evt.audio_offset / 1e7; du = evt.duration.total_seconds()
        if evt.text.strip(): words.append({"w": evt.text, "start": st, "end": st + du})
    synth.synthesis_word_boundary.connect(on_word)
    res = synth.speak_ssml_async(_ssml(text, voice, rate)).get()
    if res.reason != sdk.ResultReason.SynthesizingAudioCompleted:
        d = res.cancellation_details
        raise RuntimeError(f"Azure TTS failed: {getattr(d, 'reason', '')} {getattr(d, 'error_details', '')}")
    del synth
    return words

def azure_hindi_voices():
    sdk, cfg = _azure_config(DEFAULT_VOICE)
    synth = sdk.SpeechSynthesizer(speech_config=cfg, audio_config=None)
    r = synth.get_voices_async("hi-IN").get()
    return [(v.short_name, str(v.gender).split(".")[-1]) for v in r.voices]

# ---------------- Kokoro backup ----------------
_kpipe = None
def kokoro_say(text, path, voice="hm_omega"):
    global _kpipe
    if _kpipe is None:
        try:
            from kokoro import KPipeline
        except ImportError:
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "kokoro", "soundfile"], check=True)
            from kokoro import KPipeline
        _kpipe = KPipeline(lang_code="h")
    parts = [np.asarray(a.numpy() if hasattr(a, "numpy") else a, np.float32) for _, _, a in _kpipe(text, voice=voice, speed=1.08)]
    audio = np.concatenate(parts)
    _write_wav(path, audio)
    # estimate word timings from character lengths
    toks = text.split(); dur = len(audio) / SR
    total = sum(len(t) for t in toks) or 1; t0, out = 0.05, []
    for t in toks:
        d = (dur - 0.1) * len(t) / total
        out.append({"w": t, "start": t0, "end": t0 + d}); t0 += d
    return out

# ---------------- helpers ----------------
def _write_wav(path, audio):
    a = np.clip(audio, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())

def _read_wav(path):
    with wave.open(path, "rb") as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        a = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32767
    if ch > 1: a = a.reshape(-1, ch).mean(1)
    if sr != SR:
        x = np.linspace(0, len(a) - 1, int(len(a) * SR / sr)); a = np.interp(x, np.arange(len(a)), a).astype(np.float32)
    return a

def roman_word_times(roman_line, spoken, duration):
    """Spread the Roman caption words over the real spoken timeline.
    Spoken words (Devanagari) carry exact times; we map by position-in-sentence (character share)."""
    rw = roman_line.split()
    if not rw: return []
    if not spoken:
        spoken = [{"w": roman_line, "start": 0.05, "end": max(0.1, duration - 0.05)}]
    if len(spoken) == len(rw):          # same word count: exact 1-to-1 timing
        return [{"w": w, "start": round(s["start"], 3), "end": round(s["end"], 3)} for w, s in zip(rw, spoken)]
    # cumulative character positions of the spoken words -> time
    lens = [max(1, len(re.sub(r"\W", "", s["w"]))) for s in spoken]
    tot = sum(lens); cum = np.cumsum([0] + lens) / tot
    starts = [s["start"] for s in spoken] + [spoken[-1]["end"]]
    def t_at(frac):
        i = min(len(spoken) - 1, int(np.searchsorted(cum, frac, side="right") - 1))
        i = max(0, i); seg = (frac - cum[i]) / max(1e-6, (cum[i + 1] - cum[i]))
        return spoken[i]["start"] + seg * (spoken[i]["end"] - spoken[i]["start"])
    rl = [max(1, len(re.sub(r"\W", "", w))) for w in rw]
    rt = sum(rl); rc = np.cumsum([0] + rl) / rt
    out = []
    for j, w in enumerate(rw):
        st, en = t_at(rc[j]), t_at(min(1.0, rc[j + 1]) - 1e-6)
        out.append({"w": w, "start": round(float(st), 3), "end": round(float(max(en, st + 0.08)), 3)})
    return out

def make_voice(script, outdir="voice", voice=DEFAULT_VOICE):
    os.makedirs(outdir, exist_ok=True)
    scenes, full, t = [], [], 0.0
    engine = "azure"
    for i, sc in enumerate(script["scenes"], 1):
        path = os.path.join(outdir, f"scene_{i}.wav")
        try:
            if engine != "azure": raise RuntimeError("azure skipped")
            spoken = azure_say(sc["line_tts"], path, voice)
        except Exception as e:
            if engine == "azure": print("Azure failed, switching to Kokoro:", e)
            engine = "kokoro"
            spoken = kokoro_say(sc["line_tts"], path)
        a = _read_wav(path)
        dur = len(a) / SR
        scenes.append({"scene": i, "start": round(t, 3), "duration": round(dur, 3),
                       "words": roman_word_times(sc["line"], spoken, dur), "spoken": spoken})
        full.append(a); full.append(np.zeros(int(GAP * SR), np.float32))
        t += dur + GAP
    _write_wav(os.path.join(outdir, "voice_full.wav"), np.concatenate(full))
    info = {"engine": engine, "voice": voice if engine == "azure" else "kokoro hm_omega",
            "total": round(t, 3), "gap": GAP, "scenes": scenes}
    json.dump(info, open(os.path.join(outdir, "timings.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return info
