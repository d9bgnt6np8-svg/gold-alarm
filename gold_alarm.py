import os
import json
import urllib.request
import urllib.robotparser
from datetime import datetime
from zoneinfo import ZoneInfo
from decimal import Decimal
from bs4 import BeautifulSoup

MAX_PRICE = Decimal("4000")
MIN_DISCOUNT = Decimal("0.015")
URL = "https://www.gold.de/tools/preis-unter-spot.php"
AGENT = "PrivateGoldAlarm/1.0"

def send_message(message):
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]
    data = json.dumps({
        "chat_id": chat_id,
        "text": message
    }).encode()
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=data,
        headers={"Content-Type": "application/json"}
    )
    try:
        urllib.request.urlopen(req, timeout=30).close()
    except Exception:
        raise SystemExit("Telegram-Fehler") from None

def number(text):
    return Decimal(text.strip().replace(".", "").replace(",", "."))

def check_gold():
    robots = urllib.robotparser.RobotFileParser()
    robots.set_url("https://www.gold.de/robots.txt")
    robots.read()

    if not robots.can_fetch(AGENT, URL):
        raise SystemExit("Automatische Abfrage nicht erlaubt.")

    req = urllib.request.Request(
        URL, headers={"User-Agent": AGENT}
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        soup = BeautifulSoup(response.read(), "html.parser")

    candidates = []
    for row in soup.select("tr"):
        cells = row.find_all("td")
        if len(cells) != 11:
            continue
        try:
            weight = number(cells[6].get_text())
            price = number(cells[7].get_text())
            spot = number(cells[9].get_text())
            value = weight * spot

            if value <= 0 or price <= 0:
                continue

            discount = 1 - price / value

            if price <= MAX_PRICE and discount > MIN_DISCOUNT:
                candidates.append(discount)
        except (ValueError, ArithmeticError):
            continue

    print("Ungepruefte Kandidaten:", len(candidates))
    # Keine Meldung ohne Haendlerpruefung,
    # bestaetigtes Feingewicht und Versandkosten.

if __name__ == "__main__":
    if os.getenv("TEST_MODE") == "1":
        send_message("Gold-Alarm: Telegram funktioniert!")
    else:
        now = datetime.now(ZoneInfo("Europe/Berlin"))
        if 8 <= now.hour < 22:
            check_gold()
