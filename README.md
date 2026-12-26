# Free Games Alert

Lists free PC games from Steam, Epic Games and GOG, updated once a day.

![Preview of the Free Games Alert page](https://sloth-zip.github.io/previews/free-games-alert.jpg)

**[See today's free games](https://sloth-zip.github.io/free-games-alert/)**

It does not sign in to any store or claim anything, so it needs no passwords.

## How it works
A GitHub Actions workflow runs `build.py`, which reads the GamerPower API and publishes a web page with GitHub Pages.

GitHub may pause the daily run if the repository has no activity for 60 days. It can be switched on again in the Actions tab.

## Run it yourself
```
python3 build.py
```
Then open `site/index.html`.

## Credit
Giveaway data from [GamerPower.com](https://www.gamerpower.com).
