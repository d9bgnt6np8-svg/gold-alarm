import urllib.request
from urllib.robotparser import RobotFileParser
from bs4 import BeautifulSoup

base = "https://www.goldsilbershop.de"
agent = "PrivateGoldAlarm/1.0"
url = base + "/barrengold.html"

robots = RobotFileParser()
robots.set_url(base + "/robots.txt")
robots.read()

if not robots.can_fetch(agent, url):
    raise SystemExit("Abruf nicht erlaubt")

req = urllib.request.Request(
    url, headers={"User-Agent": agent}
)

with urllib.request.urlopen(req, timeout=30) as r:
    soup = BeautifulSoup(r.read(), "html.parser")

print("PRODUKTDATEN:")

for item in soup.select(
    '[itemtype*="schema.org/Product"]'
)[:10]:
    print(item.get_text(" ", strip=True)[:500])

print("PREISANGABEN:")

for item in soup.select(
    ".product--price, .product-price, "
    "[itemprop=price]"
)[:15]:
    print(item.get("content") or
          item.get_text(" ", strip=True))

print("JSON-LD:")

for item in soup.select(
    'script[type="application/ld+json"]'
)[:5]:
    print(item.get_text()[:1500])
