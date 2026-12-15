"""python -m sabak.voice_test
1. Sends short samples of every Hindi Azure voice (the hook line) so you can pick one.
2. Makes the full voiceover for today's script with the default voice and sends it + caption timings."""
import json, os, subprocess
from .voice import azure_hindi_voices, azure_say, make_voice, DEFAULT_VOICE
from .telegram import send_message, send_audio

def mp3(wav):
    out = wav[:-4] + ".mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", out], check=True)
    return out

def main():
    s = json.load(open("today_script.json", encoding="utf-8"))
    hook = s["scenes"][0]["line_tts"]
    os.makedirs("samples", exist_ok=True)
    try:
        voices = azure_hindi_voices()
    except Exception as e:
        voices = []; send_message(f"Could not list Azure voices: {e}")
    send_message(f"Aaj Ka Sabak - voice test\nTopic: {s['title']}\n\n{len(voices)} Hindi voices found. Samples coming...")
    for name, gender in voices[:8]:
        try:
            p = f"samples/{name}.wav"; azure_say(hook, p, name)
            send_audio(mp3(p), caption=f"{name} ({gender})")
        except Exception as e:
            send_message(f"{name} failed: {e}")
    info = make_voice(s)
    lines = [f"Full voiceover - engine: {info['engine']}, voice: {info['voice']}, length: {info['total']:.1f}s", ""]
    for sc in info["scenes"]:
        ws = " ".join(f"{w['w']}@{w['start']:.1f}" for w in sc["words"])
        lines.append(f"Scene {sc['scene']} ({sc['duration']:.1f}s): {ws}")
    send_audio(mp3("voice/voice_full.wav"), caption=f"Full voiceover: {s['title']}")
    send_message("\n".join(lines)[:3900])

if __name__ == "__main__":
    main()
