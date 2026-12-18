
import os
import json
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

MAX_PRICE = 4000
PREFERRED_PRICE = 3000
MIN_DISCOUNT = 1.5
CHECK_INTERVAL = 5
START_HOUR = 8
END_HOUR = 22

def send_message(message):
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = json.dumps({
        "chat_id": chat_id,
        "text": message
    }).encode("utf-8")
    request = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            if not json.load(response).get("ok"):
                raise RuntimeError("Telegram-Fehler")
    except Exception:
        raise SystemExit("Telegram-Versand fehlgeschlagen") from None

if __name__ == "__main__":
    if os.getenv("TEST_MODE") == "1":
        send_message(
            "🟡 Gold-Alarm: Telegram-Verbindung erfolgreich!"
        )
