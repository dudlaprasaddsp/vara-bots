import os
import sys
import requests
import yfinance as yf
from datetime import datetime, timezone, timedelta

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

if not BOT_TOKEN or not CHAT_ID:
    print("ERROR: Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID.")
    sys.exit(1)

WATCHLIST = {
    "NIFTY 50": "^NSEI",
    "SENSEX": "^BSESN",
    "RELIANCE": "RELIANCE.NS",
    "TCS": "TCS.NS",
    "HDFCBANK": "HDFCBANK.NS",
}

def send_telegram(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    resp = requests.post(
        url,
        data={
            "chat_id": CHAT_ID,
            "text": text,
            "parse_mode": "HTML",
        },
        timeout=20,
    )
    if resp.status_code != 200:
        print(f"Telegram Error: {resp.text}")
        sys.exit(1)

def run_once():
    ist = timezone(timedelta(hours=5, minutes=30))
    now_str = datetime.now(ist).strftime("%d %b %Y, %I:%M %p IST")

    lines = [f"📈 <b>NSE/BSE Market Snapshot</b>\n<i>{now_str}</i>\n"]

    for name, ticker in WATCHLIST.items():
        try:
            data = yf.Ticker(ticker).history(period="2d")
            if len(data) >= 2:
                prev_close = data["Close"].iloc[-2]
                last_price = data["Close"].iloc[-1]
                change = last_price - prev_close
                pct = (change / prev_close) * 100
                arrow = "🟢" if change >= 0 else "🔴"
                lines.append(f"{arrow} <b>{name}</b>: ₹{last_price:,.2f} ({pct:+.2f}%)")
            elif len(data) == 1:
                last_price = data["Close"].iloc[-1]
                lines.append(f"• <b>{name}</b>: ₹{last_price:,.2f}")
        except Exception as e:
            print(f"Error fetching {name}: {e}")

    lines.append("\n<i>For informational purposes only.</i>")
    send_telegram("\n".join(lines))
    print("Stock update sent successfully.")

if __name__ == "__main__":
    run_once()
