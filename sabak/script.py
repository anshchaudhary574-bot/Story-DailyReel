"""Write today's Hinglish teaching script with Gemini, check it, and fact-check it.

Output (today_script.json):
{
  "topic_id", "title",
  "scenes": [ {"line", "line_tts", "on_screen", "visual": {"type", "search", "animation", "props"}} ... ],
  "takeaway", "telegram_caption", "hashtags", "source"
}
"""
import json, re, time
from .gemini import generate_json
from .facts import get_facts

# Animation templates the video engine (Step 5) can draw when no stock clip fits.
ANIMATIONS = {
    "light_beams":   "light rays travelling, bending or splitting (light, colours, lasers, sun)",
    "objects_drop":  "many small objects falling and piling up (coins, seeds, shells, drops)",
    "flow_diagram":  "boxes connected by moving arrows, step by step (processes, how systems work)",
    "cycle":         "items moving round a circle (water cycle, seasons, recycling, loops)",
    "compare":       "two things side by side with a VS (before/after, A vs B, old vs new)",
    "timeline":      "dated points appearing along a line (history, evolution of something)",
    "counter":       "a big number counting up with a label (statistics, distances, money growing)",
    "chart_rise":    "bars or a line rising over time (growth, interest, prices)",
    "zoom_inside":   "zooming into an object to show its hidden parts (inside the body, inside a phone)",
    "orbit":         "objects orbiting a centre (planets, moon, satellites, electrons)",
    "wave":          "waves moving across the screen (sound, radio, WiFi, ocean)",
    "map_pin":       "an outline map of India or the world with pins popping up (places, routes)",
    "question_pop":  "a big question mark and floating question text (hook scenes)",
    "checklist":     "ticks appearing next to short points (tips, rules, steps)",
}

SCRIPT_PROMPT = """You write "Aaj Ka Sabak", a daily vertical reel (35-45 seconds) that teaches ONE idea to Indian viewers
in friendly spoken Hinglish, like a smart elder sibling explaining.

TOPIC: {title}
CONCEPT: {key}

FACTS (use ONLY these facts; do not add numbers, dates or claims that are not here):
\"\"\"{facts}\"\"\"

First decide the 3 key points a viewer must learn (the core "aha" of the topic must be one of them).
Then write 5 or 6 scenes:
1. Hook: a curious question or surprising fact that makes people stop scrolling.
2-4 (or 2-5). Teach the key points in order, one simple idea per scene, with everyday Indian examples.
Last. The "Yaad rakho" line: one memorable sentence. It must be different from the hook.

Language rules (very important):
- Talk like a friend, in simple spoken Hinglish. Prefer everyday words: "mud jaati hai" not "refract hoti hai",
  "takraake wapas aati hai" not "reflect hoti hai". If a science word is needed, say it once WITH its simple meaning.
- Write Hindi words in common Roman spelling: "mein", "peeche", "saamne", "kyun".

Rules for every scene:
- "line": what the voice says, 8-18 words, short and natural.
- "line_tts": the SAME sentence written in Devanagari (English words written as they sound, e.g. "मेटल", "सिस्टम").
- "on_screen": 1-3 words in CAPITALS, simple Hinglish or very common English (e.g. "7 RANG", "SURAJ PEECHE").
- "visual": what to show:
    "type": "stock" if a real video clip would show it well, else "animation"
    "search": 2-5 English words to search a stock video site (always fill this)
    "animation": the ONE template from this list whose description best matches what this scene shows
      (it is the backup if no clip is found): {anim_desc}
    "props": 1-4 short English nouns to draw (e.g. ["raindrop", "sun"])
No politics, religion, medical advice, or anything unsafe. Keep facts correct.

Return JSON:
{{"key_points": ["...", "...", "..."],
  "title": "<short catchy Hinglish title>",
  "scenes": [{{"line": "...", "line_tts": "...", "on_screen": "...",
              "visual": {{"type": "stock|animation", "search": "...", "animation": "...", "props": ["..."]}}}}],
  "takeaway": "<copy of the last scene's line>",
  "telegram_caption": "<2-3 line Hinglish caption for the post>",
  "hashtags": ["#..."]}}
{feedback}"""

CHECK_PROMPT = """You are a strict fact-checker. Here are the source facts and a script written from them.
SOURCE FACTS:
\"\"\"{facts}\"\"\"
SCRIPT LINES:
{lines}
List every line that states something false, or a specific number/date/name NOT supported by the facts.
Simple everyday examples and analogies are fine. Return JSON: {{"ok": true/false, "problems": ["line N: why"]}}"""

DEVANAGARI = re.compile(r"[ऀ-ॿ]")
BANNED = ("bjp", "congress party", "election", "religion", "medicine dose")

def validate(s):
    """Return a list of problems with the script's shape (empty list = good)."""
    p = []
    if not isinstance(s, dict): return ["not a JSON object"]
    sc = s.get("scenes")
    if not isinstance(sc, list) or not 5 <= len(sc) <= 6: p.append("need 5 or 6 scenes")
    sc = sc if isinstance(sc, list) else []
    total = 0
    for i, x in enumerate(sc, 1):
        if not isinstance(x, dict): p.append(f"scene {i} not an object"); continue
        line, tts, ons, vis = x.get("line", ""), x.get("line_tts", ""), x.get("on_screen", ""), x.get("visual") or {}
        n = len(line.split()); total += n
        if not 5 <= n <= 22: p.append(f"scene {i} line has {n} words (want 8-18)")
        if not DEVANAGARI.search(tts or ""): p.append(f"scene {i} line_tts is not in Devanagari")
        if not ons or len(ons.split()) > 4: p.append(f"scene {i} on_screen must be 1-3 words")
        if vis.get("type") not in ("stock", "animation"): p.append(f"scene {i} visual.type must be stock or animation")
        if not vis.get("search"): p.append(f"scene {i} visual.search missing")
        if vis.get("animation") not in ANIMATIONS: p.append(f"scene {i} visual.animation must be one of the list")
    if sc and not 50 <= total <= 110: p.append(f"total {total} words (want about 60-100 for 35-45 s)")
    if not s.get("title"): p.append("title missing")
    if not s.get("takeaway"): p.append("takeaway missing")
    if len(sc) >= 2 and isinstance(sc[0], dict) and isinstance(sc[-1], dict):
        from difflib import SequenceMatcher
        if SequenceMatcher(None, sc[0].get("line", "").lower(), sc[-1].get("line", "").lower()).ratio() > 0.75:
            p.append("the Yaad rakho line repeats the hook - make it different")
    jargon = [w for w in ("refract", "reflect", "disperse", "dispersion", "phenomenon", "molecule", "particle")
              if any(w in (x.get("line", "") if isinstance(x, dict) else "").lower() for x in sc)]
    if len(jargon) > 1: p.append(f"too many technical words ({', '.join(jargon)}) - use simple Hinglish")
    blob = json.dumps(s, ensure_ascii=False).lower()
    for b in BANNED:
        if re.search(r"\b" + re.escape(b) + r"\b", blob): p.append(f"contains off-limits word '{b}'")
    return p

def fact_check(script, facts):
    lines = "\n".join(f"{i}. {x['line']}" for i, x in enumerate(script["scenes"], 1))
    res, _ = generate_json(CHECK_PROMPT.format(facts=facts, lines=lines), temperature=0.1)
    if isinstance(res, list): res = res[0] if res else {"ok": True}
    return bool(res.get("ok", False)), res.get("problems", [])

def write_script(topic, tries=4):
    source, facts = get_facts(topic)
    if len(facts) < 200:
        raise RuntimeError(f"Not enough facts found on Wikipedia for '{topic['key']}'")
    feedback, last_err = "", None
    for attempt in range(1, tries + 1):
        try:
            s, model = generate_json(SCRIPT_PROMPT.format(title=topic["title"], key=topic["key"], facts=facts,
                                                          anim_desc="; ".join(f"{k} = {v}" for k, v in ANIMATIONS.items()),
                                                          feedback=feedback))
            if isinstance(s, list): s = s[0]
            probs = validate(s)
            if not probs:
                ok, fprobs = fact_check(s, facts)
                if not ok and fprobs: probs = ["fact problem: " + f for f in fprobs]
            if not probs:
                s.update({"topic_id": topic["id"], "category": topic["category"], "source": f"Wikipedia: {source}",
                          "model": model, "attempts": attempt})
                return s
            print(f"attempt {attempt} rejected: {probs}")
            feedback = "\nYOUR LAST ATTEMPT WAS REJECTED. Fix these problems:\n- " + "\n- ".join(probs)
        except Exception as e:
            last_err = e; print(f"attempt {attempt} error: {e}"); time.sleep(5 * attempt)
    raise RuntimeError(f"Could not get a good script after {tries} tries. Last error: {last_err}")

def script_as_text(s):
    out = [f"🎬 {s['title']}", f"({s.get('source', '')})", ""]
    for i, x in enumerate(s["scenes"], 1):
        v = x["visual"]
        out.append(f"{i}. {x['line']}\n   🖼 [{x['on_screen']}] {v['type']}: '{v['search']}' / {v['animation']}")
    out += ["", "🎯 Key points: " + " | ".join(s.get("key_points", [])), "", s.get("telegram_caption", ""),
            " ".join(s.get("hashtags", []))]
    return "\n".join(out)
