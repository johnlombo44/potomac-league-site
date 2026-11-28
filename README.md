# Potomac League website

The new website for the Potomac Collegiate Summer League, served by Cloudflare at potomacleague.com.

## How it works
- `public/` is the live site. Cloudflare publishes it automatically whenever this repository changes.
- `src/` holds the page sources and the shared header and footer. After editing anything in `src/`, run `python3 build.py` to rebuild `public/`.
- `public/assets/data/` holds the schedule, results and standings as JSON.

## Updating data
- 2027 schedule: `public/assets/data/schedule-2027.json` (from PCSL_2027_Schedule_Rev2_Final)
- 2026 standings, playoffs and results: `public/assets/data/season-2026.json` (from the league's 2026 PCL Stats sheet)
- Planned: read 2027 scores and standings straight from the league's Google Sheet.

## Pages
Home `/`, Schedule `/schedule/`, Scores & Standings `/scores/`, Leadership `/leadership/`. Menu items for pages not yet built link to the current site, potomacleague.org.
