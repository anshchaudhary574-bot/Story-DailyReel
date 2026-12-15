import os, requests

def _api(method):
    tok = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not tok: raise RuntimeError("TELEGRAM_BOT_TOKEN is not set")
    return f"https://api.telegram.org/bot{tok}/{method}"

def send_message(text):
    r = requests.post(_api("sendMessage"), data={"chat_id": os.environ["TELEGRAM_CHAT_ID"], "text": text}, timeout=30)
    r.raise_for_status()

def send_video(path, caption=""):
    with open(path, "rb") as f:
        r = requests.post(_api("sendVideo"), data={"chat_id": os.environ["TELEGRAM_CHAT_ID"], "caption": caption,
                                                    "supports_streaming": "true"}, files={"video": f}, timeout=300)
    r.raise_for_status()

def send_audio(path, caption=""):
    with open(path, "rb") as f:
        r = requests.post(_api("sendAudio"), data={"chat_id": os.environ["TELEGRAM_CHAT_ID"], "caption": caption},
                          files={"audio": f}, timeout=120)
    r.raise_for_status()
