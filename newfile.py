import os
import sys
import requests
import feedparser
from datetime import datetime, timezone, timedelta

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

if not BOT_TOKEN or not CHAT_ID:
    print("ERROR: Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID.")
    sys.exit(1)

FEEDS = [
    ("The Hindu", "https://www.thehindu.com/news/national/feeder/default.rss"),
    ("Times of India", "https://timesofindia.indiatimes.com/rssfeedstopstories.cms"),
]

def send_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    resp = requests.post(
        url,
        data={
            "chat_id": CHAT_ID,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        },
        timeout=20,
    )
    if resp.status_code != 200:
        print(f"Telegram Error: {resp.text}")
        sys.exit(1)

def run_once():
    ist = timezone(timedelta(hours=5, minutes=30))
    now_str = datetime.now(ist).strftime("%d %b %Y, %I:%M %p IST")

    lines = [f"📰 <b>Vara News Update</b>\n<i>{now_str}</i>\n"]
    seen_titles = set()

    for source, url in FEEDS:
        feed = feedparser.parse(url)
        lines.append(f"\n<b>{source}</b>")
        count = 0
        for entry in feed.entries:
            title = entry.title.strip()
            if title in seen_titles:
                continue
            seen_titles.add(title)
            lines.append(f"• <a href='{entry.link}'>{title}</a>")
            count += 1
            if count >= 5:
                break

    send_telegram("\n".join(lines))
    print("News update sent successfully.")

if __name__ == "__main__":
    run_once()
