"""python -m sabak.make_script [--telegram]
Picks today's topic (without marking it used), writes + checks the script, saves today_script.json."""
import argparse, json
from .topics import pick_next
from .script import write_script, script_as_text

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--telegram", action="store_true")
    a = ap.parse_args()
    topic = pick_next()
    print("Topic:", topic["title"])
    try:
        s = write_script(topic)
    except Exception as e:
        if a.telegram:
            from .telegram import send_message
            send_message(f"Aaj Ka Sabak - script FAILED for '{topic['title']}':\n{e}")
        raise
    with open("today_script.json", "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    text = script_as_text(s)
    print(text)
    if a.telegram:
        from .telegram import send_message
        send_message("Aaj Ka Sabak - script test\n\n" + text[:3900])

if __name__ == "__main__":
    main()
