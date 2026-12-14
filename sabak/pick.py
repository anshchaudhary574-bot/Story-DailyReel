"""Pick today's topic.
python -m sabak.pick                 -> show the topic (changes nothing)
python -m sabak.pick --mark-used     -> also save it to the ledger so it never repeats
python -m sabak.pick --telegram      -> also send it to Telegram
python -m sabak.pick --refill        -> top up the bank with Gemini first if it is low
"""
import argparse, json, os
from .topics import pick_next, mark_used, available, load_used

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mark-used", default="false")
    ap.add_argument("--telegram", action="store_true")
    ap.add_argument("--refill", action="store_true")
    a = ap.parse_args()
    if a.refill:
        from .refill import refill_if_low
        try: refill_if_low()
        except Exception as e: print("refill skipped:", e)
    t = pick_next()
    left = len(available()) - 1
    print(json.dumps(t, ensure_ascii=False))
    with open(os.environ.get("TOPIC_OUT", "today_topic.json"), "w", encoding="utf-8") as f:
        json.dump(t, f, ensure_ascii=False)
    mark = a.mark_used.lower() in ("1", "true", "yes")
    if mark: mark_used(t)
    if a.telegram:
        from .telegram import send_message
        status = "Saved to ledger (will not repeat)." if mark else "Test only - not saved."
        msg = ("Aaj Ka Sabak - topic test\n\n" + t["title"] + "\nCategory: " + t["category"] + "\n" + status +
               "\nTopics left in bank: " + str(left) + "  |  Used so far: " + str(len(load_used())))
        send_message(msg)

if __name__ == "__main__":
    main()
