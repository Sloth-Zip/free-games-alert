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
<meta name="theme-color" content="#070816">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Michroma&family=DM+Sans:wght@300;400;500;600&family=Share+Tech+Mono&display=swap">
<style>
/* Same look as the portfolio: dark chrome, glass cards, iridescent accents. */
:root {{ --bg: #070816; --ink: #eef2ff; --mute: #aab2d6; --ice: #9fd8ff; --pink: #ff9ad5; --line: rgba(238,242,255,.22); color-scheme: dark; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0 auto; max-width: 64rem; min-height: 100vh; padding: max(16px, env(safe-area-inset-top, 0px)) max(16px, env(safe-area-inset-right, 0px)) 32px max(16px, env(safe-area-inset-left, 0px)); font-family: "DM Sans", "Helvetica Neue", Arial, sans-serif; line-height: 1.6; background: var(--bg); color: var(--ink); }}
body::before {{ content: ""; position: fixed; inset: 0; z-index: -1; pointer-events: none; background: radial-gradient(ellipse at 80% 10%, rgba(159,216,255,.2), transparent 55%), radial-gradient(ellipse at 10% 95%, rgba(255,154,213,.16), transparent 55%), var(--bg); }}
.home {{ display: inline-block; margin: 4px 0 14px; padding: 12px 18px; border-radius: 999px; text-decoration: none; font-family: "Share Tech Mono", ui-monospace, Menlo, monospace; font-size: .85rem; letter-spacing: .12em; text-transform: uppercase; color: var(--ink); background: rgba(14,16,40,.62); border: 1px solid rgba(255,255,255,.3); box-shadow: inset 0 1px 0 rgba(255,255,255,.3); }}
.home:hover {{ color: var(--ice); }}
h1 {{ margin: 0 0 .6rem; font-family: "Michroma", "Arial Black", Arial, sans-serif; font-weight: 400; text-transform: uppercase; font-size: clamp(1.6rem, 7vw, 2.8rem); line-height: 1.15; background: linear-gradient(180deg, #fff 0%, #c4cdf0 36%, #6c76a8 50%, #d9e3ff 58%, #fff 100%); -webkit-background-clip: text; background-clip: text; color: transparent; filter: drop-shadow(0 0 22px rgba(159,216,255,.35)); }}
h2 {{ margin: 2rem 0 .8rem; font-family: "Share Tech Mono", ui-monospace, Menlo, monospace; font-weight: 400; font-size: .9rem; letter-spacing: .2em; text-transform: uppercase; color: var(--ice); }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(min(15rem, 100%), 1fr)); gap: 1rem; }}
article {{ background: rgba(14,16,40,.62); border: 1px solid rgba(255,255,255,.26); border-radius: 16px; padding: 1rem; backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px); box-shadow: inset 0 1px 0 rgba(255,255,255,.25), 0 16px 40px rgba(0,0,0,.35); }}
article h3 {{ margin: .7rem 0 .3rem; font-size: 1.05rem; font-weight: 600; }}
article p {{ margin: .3rem 0; color: var(--mute); }}
article a {{ display: inline-block; margin-top: .3rem; padding: .6rem 1.1rem; min-height: 44px; border-radius: 999px; text-decoration: none; color: #0a0c20; background: linear-gradient(180deg, #fff 0%, #d4e8ff 45%, #9fd8ff 52%, #d7c4ff 100%); font-weight: 600; }}
article a:hover {{ filter: brightness(1.08); }}
img {{ display: block; width: 100%; border-radius: 10px; border: 1px solid rgba(255,255,255,.3); }}
a {{ color: var(--ice); }}
a:focus-visible {{ outline: 2px solid var(--pink); outline-offset: 3px; }}
small {{ color: var(--mute); }}
</style>
</head>
<body>
<a class="home" href="https://sloth-zip.github.io/">&larr; Portfolio</a>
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
