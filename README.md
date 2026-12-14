# Aaj Ka Sabak – daily teaching reels

A new Hinglish teaching story every day, sent to Telegram. A topic is never repeated.

## How the no-repeat system works
- `data/topics.json` – bank of topic ideas (300 to start, 10 categories).
- `data/used_topics.json` – ledger of every topic already made. The workflow commits it after each run.
- Before a topic is picked or added, it is compared with everything used:
  1. **Word check** – same concept words (e.g. "hiccup" vs "hiccups") = duplicate.
  2. **Meaning check** – Gemini embeddings catch the same idea in different words.
- Categories rotate daily: science → money → history → technology → human body → space → nature → everyday → life skills → India.
- When fewer than 30 unused topics are left, Gemini suggests 50 more, and each one passes the same checks.

## Secrets needed (Settings → Secrets and variables → Actions)
`GEMINI_API_KEY`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `PIXABAY_API_KEY`

## Test it
Actions → **Step 2 - topic test** → Run workflow.
Leave "mark_used" off for a test; it sends today's topic to Telegram and checks the Gemini and Pixabay keys.
