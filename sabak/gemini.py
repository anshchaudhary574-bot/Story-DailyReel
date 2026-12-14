"""Tiny Gemini REST client (free tier). Picks a current 'flash' model automatically."""
import os, json, re, requests

API = "https://generativelanguage.googleapis.com/v1beta"

def _key():
    k = os.environ.get("GEMINI_API_KEY")
    if not k: raise RuntimeError("GEMINI_API_KEY is not set")
    return k

def pick_model():
    if os.environ.get("GEMINI_MODEL"): return os.environ["GEMINI_MODEL"]
    r = requests.get(f"{API}/models", params={"key": _key(), "pageSize": 200}, timeout=30)
    r.raise_for_status()
    names = [m["name"].split("/")[-1] for m in r.json().get("models", [])
             if "generateContent" in m.get("supportedGenerationMethods", [])]
    bad = ("image", "tts", "audio", "live", "embedding", "vision", "thinking", "exp", "preview", "lite")
    flash = [n for n in names if "flash" in n and not any(b in n for b in bad)]
    if not flash: flash = [n for n in names if "flash" in n] or names
    def ver(n):
        m = re.search(r"gemini-(\d+(?:\.\d+)?)", n)
        return float(m.group(1)) if m else 0.0
    flash.sort(key=lambda n: (ver(n), "latest" not in n), reverse=True)
    return flash[0]

def generate_json(prompt, temperature=0.9):
    model = pick_model()
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature, "responseMimeType": "application/json"}}
    r = requests.post(f"{API}/models/{model}:generateContent", params={"key": _key()}, json=body, timeout=120)
    r.raise_for_status()
    text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
    text = text.strip().removeprefix("```json").removesuffix("```").strip()
    return json.loads(text), model
