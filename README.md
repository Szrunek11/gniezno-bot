# Gniezno Bot - Tylko Bezpieczeństwo + Weryfikacja

## Hosting Railway.app (darmowy)
1. Wejdź na railway.app -> Login with GitHub
2. New Project -> Deploy from GitHub repo -> wybierz to repo
3. Variables -> New Variable: DISCORD_TOKEN = token bota
4. Deploy - bot online 24/7

## Hosting Render.com
1. render.com -> New -> Background Worker
2. Build: pip install -r requirements.txt
3. Start: python main.py
4. Environment: DISCORD_TOKEN = token

Komendy:
- /setup - tworzy weryfikację (widzi @everyone) + logi + kancelaria Prymasa
- Ochrona działa sama: Anty-Raid, Anty-Nuke, Anty-Spam