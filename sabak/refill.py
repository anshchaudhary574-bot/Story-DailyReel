"""Ask Gemini for new topic ideas when the bank runs low. Every idea passes the no-repeat check."""
from .topics import load_bank, load_used, available, add_topics, CATEGORY_ORDER
from .gemini import generate_json

LOW_WATER = 30
PER_CALL = 50

PROMPT = """You plan topics for "Aaj Ka Sabak", a daily 45-second Hinglish teaching reel for Indian viewers.
Suggest {n} NEW topics. Each must teach one clear, settled, factual idea that can be explained visually
(science, money basics, history of inventions/places, technology, the human body, space, nature/animals,
how everyday things are made, life skills, India facts).
Avoid: politics, religion, news/current events, medical advice, anything violent or controversial.
Do NOT suggest anything similar to these already-covered concepts:
{covered}

Return a JSON array of objects with exactly these fields:
"category": one of {cats}
"title": a short catchy Hinglish question in Roman script (e.g. "Hichki kyun aati hai?")
"key": 2-5 English words naming the core concept (e.g. "hiccups")
Spread them across all categories."""

def refill_if_low(force=False):
    free = available()
    if len(free) >= LOW_WATER and not force:
        return []
    covered = [t["key"] for t in load_used()] + [t["key"] for t in load_bank()]
    prompt = PROMPT.format(n=PER_CALL, covered=", ".join(covered[-600:]), cats=CATEGORY_ORDER)
    ideas, model = generate_json(prompt)
    if isinstance(ideas, dict): ideas = next((v for v in ideas.values() if isinstance(v, list)), [])
    added = add_topics(ideas)
    print(f"refill: Gemini ({model}) suggested {len(ideas)}, added {len(added)} new topics")
    return added
