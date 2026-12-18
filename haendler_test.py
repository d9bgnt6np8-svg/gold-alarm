import urllib.request
from urllib.robotparser import RobotFileParser

base = "https://www.goldsilbershop.de"
agent = "PrivateGoldAlarm/1.0"

robots = RobotFileParser()
robots.set_url(base + "/robots.txt")
robots.read()

pages = [
    "/preisliste.html",
    "/barrengold.html",
    "/versandkosten.html"
]

for page in pages:
    url = base + page

    if not robots.can_fetch(agent, url):
        print(page, "NICHT ERLAUBT")
        continue

    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": agent}
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            print(page, "OK", r.status)
            print("Bytes:", len(r.read()))
    except Exception as e:
        print(page, "FEHLER:", e)
