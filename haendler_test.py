import urllib.request
from urllib.robotparser import RobotFileParser
from bs4 import BeautifulSoup
import re

base = "https://www.goldsilbershop.de"
agent = "PrivateGoldAlarm/1.0"
url = base + "/goldbarren/1-g-goldbarren-diverse.html"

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

print("TABELLEN:", len(soup.select("table")))

for row in soup.select("tr")[:25]:
    print(row.get_text(" ", strip=True)[:300])

print("GOLD-PRODUKTLINKS:")

count = 0
for link in soup.select("a[href]"):
    text = link.get_text(" ", strip=True)
    if re.search(r"goldbarren|krugerrand|maple leaf", text, re.I):
        print(text[:120], link["href"])
        count += 1
        if count >= 15:
            break

print("SICHTBARE PREISE:")

text = soup.get_text(" ", strip=True)
prices = re.findall(
    r"\d[\d.]*,\d{2}\s*(?:€|EUR)", text
)

print(prices[:30])
