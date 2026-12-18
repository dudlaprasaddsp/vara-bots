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
    "INFY": "INFY.NS",
    "ICICIBANK": "ICICIBANK.NS",
    "SBIN": "SBIN.NS",
}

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

    lines = [f"📈 <b>NSE/BSE Market Snapshot</b>\n<i>{now_str}</i>\n"]
    alerts = []

    for name, ticker in WATCHLIST.items():
        try:
            data = yf.Ticker(ticker).history(period="10d")
            if len(data) >= 2:
                prev_close = data["Close"].iloc[-2]
                last_row = data.iloc[-1]
                last_price = last_row["Close"]
                change = last_price - prev_close
                pct = (change / prev_close) * 100
                arrow = "🟢" if change >= 0 else "🔴"
                lines.append(f"{arrow} <b>{name}</b>: ₹{last_price:,.2f} ({pct:+.2f}%)")

                if not ticker.startswith("^") and len(data) >= 5:
                    avg_vol = data["Volume"].iloc[:-1].mean()
                    last_vol = last_row["Volume"]
                    if avg_vol > 0 and last_vol >= 1.5 * avg_vol:
                        ratio = last_vol / avg_vol
                        alerts.append(f"🔥 <b>{name}</b> Volume Spike ({ratio:.1f}x avg)")

                    day_high = last_row["High"]
                    day_low = last_row["Low"]
                    if day_high > day_low:
                        if (day_high - last_price) / (day_high - day_low) <= 0.10:
                            alerts.append(f"🚀 <b>{name}</b> near Day High (₹{day_high:,.2f})")
                        elif (last_price - day_low) / (day_high - day_low) <= 0.10:
                            alerts.append(f"⚠️ <b>{name}</b> near Day Low (₹{day_low:,.2f})")
        except Exception as e:
            print(f"Error fetching {name}: {e}")

    if alerts:
        lines.append("\n<b>⚡ VIP Alerts</b>")
        lines.extend(alerts)

    lines.append("\n🛒 <a href='https://dudla-2.myshopify.com'>Check today's top deals at Dudla Store</a>")
    lines.append("<i>For informational purposes only.</i>")
    send_telegram("\n".join(lines))
    print("Stock update with VIP alerts and store promo sent successfully.")

if __name__ == "__main__":
    run_once()
