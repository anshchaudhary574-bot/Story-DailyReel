"""Get real facts for a topic from Wikipedia (free, no key)."""
import re, requests

HEAD = {"User-Agent": "AajKaSabakBot/1.0 (daily educational reels; github.com/anshchaudhary574-bot/Story-DailyReel)"}
WIKI = "https://en.wikipedia.org/w/api.php"

def _search(q):
    r = requests.get(WIKI, params={"action": "query", "list": "search", "srsearch": q, "srlimit": 3,
                                   "format": "json"}, headers=HEAD, timeout=30)
    r.raise_for_status()
    return [h["title"] for h in r.json()["query"]["search"]]

def _extract(title, chars=2500):
    r = requests.get(WIKI, params={"action": "query", "prop": "extracts", "explaintext": 1, "exsectionformat": "plain",
                                   "titles": title, "redirects": 1, "format": "json"}, headers=HEAD, timeout=30)
    r.raise_for_status()
    page = next(iter(r.json()["query"]["pages"].values()))
    text = page.get("extract", "")
    text = re.sub(r"\n{2,}", "\n", text)
    return text[:chars]

def get_facts(topic):
    """Returns (source_title, facts_text). Uses the topic's English key to search."""
    titles = _search(topic["key"]) or _search(topic["title"])
    if not titles:
        return None, ""
    best = titles[0]
    text = _extract(best)
    if len(text) < 400 and len(titles) > 1:            # weak article: add the next one
        text += "\n" + _extract(titles[1], 1500)
    return best, text
