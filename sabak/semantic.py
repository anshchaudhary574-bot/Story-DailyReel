"""Meaning-based duplicate check with Gemini embeddings (free tier).
Catches the same idea in different words, e.g. "how planes fly" vs "airplane lift".
Embeddings are cached in data/embeddings.json so each concept is embedded only once."""
import json, os, math, requests
from .gemini import API, _key

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "data", "embeddings.json")
_model = None
_cache = None

def _load():
    global _cache
    if _cache is None:
        try: _cache = json.load(open(CACHE, encoding="utf-8"))
        except FileNotFoundError: _cache = {}
    return _cache

def _save():
    json.dump(_cache, open(CACHE, "w", encoding="utf-8"))

def _pick():
    global _model
    if _model: return _model
    r = requests.get(f"{API}/models", params={"key": _key(), "pageSize": 200}, timeout=30); r.raise_for_status()
    names = [m["name"].split("/")[-1] for m in r.json().get("models", []) if "embedContent" in m.get("supportedGenerationMethods", [])]
    if not names: raise RuntimeError("no embedding model available")
    names.sort(key=lambda n: ("gemini" in n, "exp" not in n, n), reverse=True)
    _model = names[0]; return _model

def _text(t): return f"{t['key']} - {t.get('title', '')}"

def embed(topics):
    cache = _load(); todo = [t for t in topics if _text(t) not in cache]
    model = _pick()
    for i in range(0, len(todo), 90):
        batch = todo[i:i + 90]
        body = {"requests": [{"model": f"models/{model}", "content": {"parts": [{"text": _text(t)}]},
                              "taskType": "SEMANTIC_SIMILARITY"} for t in batch]}
        r = requests.post(f"{API}/models/{model}:batchEmbedContents", params={"key": _key()}, json=body, timeout=120)
        r.raise_for_status()
        for t, e in zip(batch, r.json()["embeddings"]): cache[_text(t)] = e["values"]
    if todo: _save()
    return [cache[_text(t)] for t in topics]

def _cos(a, b):
    d = sum(x * y for x, y in zip(a, b)); na = math.sqrt(sum(x * x for x in a)); nb = math.sqrt(sum(y * y for y in b))
    return d / (na * nb + 1e-9)

def closest(topic, others):
    vecs = embed([topic] + list(others))
    best, score = None, -1
    for o, v in zip(others, vecs[1:]):
        s = _cos(vecs[0], v)
        if s > score: best, score = o, s
    return best, score
