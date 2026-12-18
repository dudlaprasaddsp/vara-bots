import os
import sys
import json
import requests
import feedparser
from datetime import datetime, timezone, timedelta

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
SEEN_FILE = "seen_articles.json"
MAX_SEEN = 200  # Keeps the file small

if not BOT_TOKEN or not CHAT_ID:
    print("ERROR: Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID.")
    sys.exit(1)

FEEDS = [
    ("The Hindu", "https://www.thehindu.com/news/national/feeder/default.rss"),
    ("Times of India", "https://timesofindia.indiatimes.com/rssfeedstopstories.cms"),
]

def load_seen():
    if os.path.exists(SEEN_FILE):
        try:
            with open(SEEN_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def save_seen(seen_list):
    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump(seen_list[-MAX_SEEN:], f, ensure_ascii=False, indent=2)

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
    seen_list = load_seen()
    seen_set = set(seen_list)

    ist = timezone(timedelta(hours=5, minutes=30))
    now_str = datetime.now(ist).strftime("%d %b %Y, %I:%M %p IST")

    lines = [f"📰 <b>Vara News Update</b>\n<i>{now_str}</i>\n"]
    new_count = 0

    for source, url in FEEDS:
        feed = feedparser.parse(url)
        source_items = []
        for entry in feed.entries:
            link = entry.get("link", "").strip()
            title = entry.get("title", "").strip()
            if not title or not link:
                continue
            if link in seen_set or title in seen_set:
                continue

            seen_set.add(link)
            seen_list.append(link)
            source_items.append(f"• <a href='{link}'>{title}</a>")
            new_count += 1
            if len(source_items) >= 5:
                break

        if source_items:
            lines.append(f"\n<b>{source}</b>")
            lines.extend(source_items)

    if new_count == 0:
        print("No new headlines to post. Skipping Telegram message.")
        return

    lines.append("\n🛒 <a href='https://dudla-2.myshopify.com'>Check today's top deals at Dudla Store</a>")
    send_telegram("\n".join(lines))
    save_seen(seen_list)
    print(f"Sent {new_count} new headlines and updated {SEEN_FILE}.")

if __name__ == "__main__":
    run_once()
