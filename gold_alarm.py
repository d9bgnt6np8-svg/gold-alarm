import os
import json
import urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from decimal import Decimal

SPOT_URL = "https://api.gold-api.com/price/XAU/EUR"

OUNCE_GRAMS = Decimal("31.1034768")
MAX_PRICE = Decimal("4000")
PREFERRED_PRICE = Decimal("3000")
MIN_DISCOUNT = Decimal("0.015")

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
        with urllib.request.urlopen(req, timeout=30) as r:
            result = json.load(r)
            if not result.get("ok"):
                raise ValueError()
    except Exception:
        raise SystemExit("Telegram-Fehler") from None

def get_gold_spot():
    req = urllib.request.Request(
        SPOT_URL,
        headers={"Accept": "application/json"}
    )

    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r, parse_float=Decimal)

    if data["currency"] != "EUR":
        raise ValueError("Falsche Waehrung")

    if data["symbol"] != "XAU":
        raise ValueError("Falsches Edelmetall")

    price = Decimal(str(data["price"]))

    if not price.is_finite() or price <= 0:
        raise ValueError("Ungueltiger Goldpreis")

    updated = datetime.fromisoformat(
        data["updatedAt"].replace("Z", "+00:00")
    )

    age = (
        datetime.now(timezone.utc) - updated
    ).total_seconds()

    if age > 600 or age < -60:
        raise ValueError("Spotpreis nicht aktuell")

    return price, price / OUNCE_GRAMS, updated

def euro(value):
    return f"{value:.2f}".replace(".", ",") + " EUR"

def check_offer(weight, price, shipping, fees, spot):
    total = price + shipping + fees
    material = weight * spot

    if material <= 0 or total <= 0:
        return None

    savings = material - total
    discount = savings / material

    if total > MAX_PRICE:
        return None

    if discount <= MIN_DISCOUNT:
        return None

    return {
        "total": total,
        "material": material,
        "savings": savings,
        "discount": discount
    }

def main():
    test = os.getenv("TEST_MODE") == "1"
    now = datetime.now(ZoneInfo("Europe/Berlin"))

    if not test and not 8 <= now.hour < 22:
        print("Ausserhalb der Ueberwachungszeit")
        return

    ounce, gram, updated = get_gold_spot()

    local_time = updated.astimezone(
        ZoneInfo("Europe/Berlin")
    )

    lines = [
        "🟡 GOLD-TICKER",
        "",
        "Live-Goldspot erfolgreich abgerufen",
        "Stand: " + local_time.strftime("%d.%m.%Y %H:%M:%S"),
        "Feinunze: " + euro(ounce),
        "Gramm: " + euro(gram),
        "",
        "Schnappchengrenzen inkl. Versand:"
    ]

    weights = [
        ("1 g", Decimal("1")),
        ("2,5 g", Decimal("2.5")),
        ("5 g", Decimal("5")),
        ("10 g", Decimal("10")),
        ("20 g", Decimal("20")),
        ("1 oz", OUNCE_GRAMS)
    ]

    for name, weight in weights:
        limit = weight * gram * (1 - MIN_DISCOUNT)
        lines.append(
            name + ": unter " + euro(limit)
        )

    lines.append("")
    lines.append("Spotpreis-API funktioniert.")
    lines.append("Haendleranbindung noch offen.")

    message = "\n".join(lines)
    print(message)

    if test:
        send_message(message)

if __name__ == "__main__":
    main()
