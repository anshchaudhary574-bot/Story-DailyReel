"""Tiny Gemini REST client (free tier).
Finds the available 'flash' models and, if one is busy (503), rate-limited (429) or slow,
automatically tries the next one."""
import os, json, re, time, requests

API = "https://generativelanguage.googleapis.com/v1beta"
RETRY_CODES = (429, 500, 502, 503, 504)
_models = None

def _key():
    k = os.environ.get("GEMINI_API_KEY")
    if not k: raise RuntimeError("GEMINI_API_KEY is not set")
    return k

def _ver(n):
    m = re.search(r"gemini-(\d+(?:\.\d+)?)", n)
    return float(m.group(1)) if m else 0.0

def pick_models():
    """Flash models to try, best first. GEMINI_MODEL (if set) is tried first."""
    global _models
    if _models: return _models
    r = requests.get(f"{API}/models", params={"key": _key(), "pageSize": 200}, timeout=30)
    r.raise_for_status()
    names = [m["name"].split("/")[-1] for m in r.json().get("models", [])
             if "generateContent" in m.get("supportedGenerationMethods", [])]
    bad = ("image", "tts", "audio", "live", "embedding", "vision", "thinking", "exp", "preview", "computer")
    flash = [n for n in names if "flash" in n and not any(b in n for b in bad)]
    full = sorted([n for n in flash if "lite" not in n], key=_ver, reverse=True)
    lite = sorted([n for n in flash if "lite" in n], key=_ver, reverse=True)
    order = full[:3] + lite[:2] + full[3:]          # newest few, then light models as backup
    if os.environ.get("GEMINI_MODEL"):
        order = [os.environ["GEMINI_MODEL"]] + [n for n in order if n != os.environ["GEMINI_MODEL"]]
    _models = order or names
    print("Gemini models to try:", _models[:6])
    return _models

def pick_model():
    return pick_models()[0]

def generate_json(prompt, temperature=0.9):
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature, "responseMimeType": "application/json"}}
    errors = []
    for model in pick_models()[:6]:
        for attempt in range(2):
            try:
                r = requests.post(f"{API}/models/{model}:generateContent", params={"key": _key()}, json=body, timeout=90)
                if r.status_code in RETRY_CODES:
                    errors.append(f"{model}: {r.status_code}")
                    time.sleep(4 * (attempt + 1)); continue
                r.raise_for_status()
                text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                text = text.strip().removeprefix("```json").removesuffix("```").strip()
                return json.loads(text), model
            except (requests.Timeout, requests.ConnectionError) as e:
                errors.append(f"{model}: {type(e).__name__}"); time.sleep(3)
            except (KeyError, IndexError, json.JSONDecodeError) as e:
                errors.append(f"{model}: bad reply ({type(e).__name__})"); break
        print("Gemini model busy, trying next:", errors[-1])
    raise RuntimeError("All Gemini models failed: " + "; ".join(errors[-6:]))
