"""Fetch current free PC game giveaways and write them to site/index.html."""
import json
import os
import urllib.request
from datetime import datetime, timezone
from html import escape

STORES = {"Steam": "steam", "Epic Games": "epic-games-store", "GOG": "gog"}
API = "https://www.gamerpower.com/api/giveaways?type=game&platform="


def fetch(platform):
    with urllib.request.urlopen(API + platform, timeout=30) as response:
        body = response.read()
    data = json.loads(body) if body.strip() else []
    # The service may send a message object, not a list, when there is nothing to show.
    return data if isinstance(data, list) else []


def card(game):
    url = str(game.get("open_giveaway_url", ""))
    if not url.startswith("https://"):
        return ""
    image = str(game.get("thumbnail", ""))
    picture = f'<img src="{escape(image)}" alt="">' if image.startswith("https://") else ""
    end = game.get("end_date")
    ends = f"Ends {end}" if end and end != "N/A" else "No end date listed"
    return (f'<article>{picture}<h3>{escape(str(game.get("title", "Untitled")))}</h3>'
            f'<p>{escape(ends)}</p><p><a href="{escape(url)}">Claim it</a></p></article>')


def page(results):
    sections = ""
    for store, games in results.items():
        cards = "".join(card(g) for g in games) or "<p>Nothing free right now.</p>"
        sections += f"<h2>{escape(store)}</h2><div class='grid'>{cards}</div>"
    updated = datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Free Games Alert</title>
<style>
body {{ margin: 0 auto; max-width: 60rem; padding: 1rem; font-family: system-ui, sans-serif; background: #070a14; color: #e6ecff; }}
h1 {{ color: #22d3ee; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(15rem, 1fr)); gap: 1rem; }}
article {{ background: #141b34; border: 1px solid #2b3563; border-radius: 1rem; padding: 1rem; }}
img {{ width: 100%; border-radius: .5rem; }}
a {{ color: #67e8f9; }}
</style>
</head>
<body>
<h1>Free Games Alert</h1>
<p>Updated {updated}. Check the offer on the store before claiming.</p>
{sections}
<p><small>Giveaway data from <a href="https://www.gamerpower.com">GamerPower.com</a>.</small></p>
</body>
</html>
"""


if __name__ == "__main__":
    results = {store: fetch(platform) for store, platform in STORES.items()}
    os.makedirs("site", exist_ok=True)
    with open("site/index.html", "w", encoding="utf-8") as file:
        file.write(page(results))
    print({store: len(games) for store, games in results.items()})
