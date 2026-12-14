"""Topic bank + no-repeat ledger.

data/topics.json      - the bank of topic ideas
data/used_topics.json - every topic ever made (never picked again)
"""
import json, os, re, datetime
from difflib import SequenceMatcher

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_PATH = os.path.join(ROOT, "data", "topics.json")
USED_PATH = os.path.join(ROOT, "data", "used_topics.json")

# Order the categories rotate in, one per day.
CATEGORY_ORDER = ["science", "money", "history", "technology", "human_body",
                  "space", "nature", "everyday", "life_skills", "india"]

STOP = set("""a an the of and or in on to for is are was how why what do does kya kyun kaise kaun kab kahan hai hain hota hoti
hote ka ki ke se mein me ko aur ek ya par pe tak bhi hi banta banti bante bana banaye gaye karta karti karte kar kaam kahani
simple bhasha working work works basics process formation making made making invention origin history story
khoj hui badla badli chalta chalti nikalta jaata jaati hamesha itna itne zyada sabse duniya humare humari apne
kis cheez ki kya tarika tareeka""".split())

def _load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default

def _save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

def load_bank(): return _load(BANK_PATH, [])
def load_used(): return _load(USED_PATH, [])

def _tokens(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    out = set()
    for w in words:
        if w in STOP or len(w) < 2: continue
        if len(w) > 4 and w.endswith("s"): w = w[:-1]          # planets -> planet
        if len(w) > 5 and w.endswith("ing"): w = w[:-3]       # shedding -> shedd
        out.add(w)
    return out

def similarity(a, b):
    """0..1 how alike two topics are, by concept key words (titles count a little)."""
    ka, kb = a["key"].lower().strip(), b["key"].lower().strip()
    if ka == kb: return 1.0
    ta, tb = _tokens(ka), _tokens(kb)
    if not ta or not tb: return 0.0
    jac = len(ta & tb) / len(ta | tb)
    ca, cb = " ".join(sorted(ta)), " ".join(sorted(tb))
    ratio = SequenceMatcher(None, ca, cb).ratio()
    ratio = ratio if ratio >= 0.9 else 0.0                     # only near-identical spellings
    tta, ttb = _tokens(a.get("title", "")), _tokens(b.get("title", ""))
    tjac = len(tta & ttb) / max(1, len(tta | ttb)) if len(tta & ttb) >= 2 else 0.0
    return max(jac, ratio, tjac * 0.9)

DUP_THRESHOLD = 0.6

def is_duplicate(topic, others, threshold=DUP_THRESHOLD, semantic=False):
    for o in others:
        if o.get("id") == topic.get("id"): return o
        if similarity(topic, o) >= threshold: return o
    if semantic and others:
        from .semantic import closest
        hit, score = closest(topic, others)
        if hit is not None and score >= SEMANTIC_THRESHOLD: return hit
    return None

SEMANTIC_THRESHOLD = 0.88

def available(bank=None, used=None):
    bank = load_bank() if bank is None else bank
    used = load_used() if used is None else used
    return [t for t in bank if not is_duplicate(t, used)]

def next_category(used):
    if not used: return CATEGORY_ORDER[0]
    last = used[-1].get("category")
    i = CATEGORY_ORDER.index(last) if last in CATEGORY_ORDER else -1
    return CATEGORY_ORDER[(i + 1) % len(CATEGORY_ORDER)]

def pick_next():
    """Pick today's topic: next category in the rotation that still has unused topics."""
    bank, used = load_bank(), load_used()
    free = available(bank, used)
    if not free: raise RuntimeError("Topic bank is empty - run refill")
    cat = next_category(used)
    order = []
    for k in range(len(CATEGORY_ORDER)):
        c = CATEGORY_ORDER[(CATEGORY_ORDER.index(cat) + k) % len(CATEGORY_ORDER)]
        order += [t for t in free if t["category"] == c]
    for t in order:                      # final meaning-based check (needs GEMINI_API_KEY)
        try:
            if is_duplicate(t, used, semantic=True): continue
        except Exception as e:
            print("semantic check skipped:", e)
        return t
    raise RuntimeError("Every remaining topic is too close to a used one - run refill")

def mark_used(topic, date=None):
    used = load_used()
    if is_duplicate(topic, used): raise RuntimeError(f"Already used: {topic['title']}")
    used.append({"id": topic["id"], "category": topic["category"], "title": topic["title"],
                 "key": topic["key"], "date": date or datetime.date.today().isoformat()})
    _save(USED_PATH, used)

def add_topics(new_topics):
    """Add new ideas to the bank, skipping anything similar to the bank or the ledger."""
    bank, used = load_bank(), load_used()
    added = []
    for t in new_topics:
        if not t.get("title") or not t.get("key") or t.get("category") not in CATEGORY_ORDER: continue
        if is_duplicate(t, used) or is_duplicate(t, bank) or is_duplicate(t, added): continue
        try:
            if is_duplicate(t, used + bank + added, semantic=True): continue
        except Exception as e:
            print("semantic check skipped:", e)
        n = sum(1 for b in bank + added if b["category"] == t["category"]) + 1
        t = {"id": f"{t['category'][:3]}-g{n:03d}-{datetime.date.today():%y%m%d}", "category": t["category"],
             "title": t["title"].strip(), "key": t["key"].strip().lower()}
        added.append(t)
    _save(BANK_PATH, bank + added)
    return added
