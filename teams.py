"""Generates the Teams index and one page per team, from the data files.

Edit the COACHES / NOTES below, or the JSON in public/assets/data/, then run build.py.
Rosters stay empty until the 2027 Player Draft; add players to ROSTERS when they're set.
"""
import datetime
import json

COACHES = {  # head coaches, from the current site — confirm for 2027
    "Brewers": "Carson Carroll", "Bunt Cakes": "Ky Parrott", "Chili Dogs": "Robbie Robeson",
    "Gators": "Dane Pototsky", "Hot Wings": "Morgan Spencer", "Rough Riders": "Mitch Mendler",
    "Sliders": "Anthony Felt", "Yard Dogs": "Jeffrey Rabberman",
}

# Add players after the draft, e.g. "Hot Wings": [{"num": "12", "name": "Pat Smith", "pos": "RHP", "school": "Georgetown"}]
ROSTERS = {}

PLAYOFF_2026 = {
    "Hot Wings": "2026 Champions", "Yard Dogs": "2026 Runner-up",
    "Gators": "Lost in 2026 semifinal", "Rough Riders": "Lost in 2026 semifinal",
    "Sliders": "Lost in 2026 first round", "Chili Dogs": "Lost in 2026 first round",
    "Brewers": "Lost in 2026 first round", "Bunt Cakes": "Lost in 2026 first round",
}

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")


def fmt(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{DAYS[d.weekday()]}, {MONTHS[d.month - 1]} {d.day}"


def pages(out):
    data = out / "assets/data"
    teams = json.loads((data / "teams.json").read_text())
    games = json.loads((data / "schedule-2027.json").read_text())["games"]
    s26 = json.loads((data / "season-2026.json").read_text())
    stand = {r["team"]: r for r in s26["standings"]}
    by_name = {t["name"]: t for t in teams}

    # ---- index ----
    cards = []
    for t in teams:
        r = stand.get(t["name"])
        rec = f'{r["w"]}–{r["l"]} in 2026' if r else ""
        cards.append(
            f'<a class="team-card" href="/teams/{t["slug"]}/">'
            f'<span class="badge"><img src="{t["logo"]}" alt="" loading="lazy"></span>'
            f'<span class="display tn">{esc(t["name"])}</span>'
            f'<span class="tc">Head coach: {esc(COACHES.get(t["name"], "TBA"))}</span>'
            f'<span class="tr">{rec}{" · " + PLAYOFF_2026[t["name"]] if t["name"] == "Hot Wings" else ""}</span></a>')
    index = f'''<section class="page-title">
  <div class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb">Teams</nav>
    <h1 class="display">The Teams</h1>
    <p>Eight clubs, one ballpark. Every Potomac League game is played at Capital One Park in Tysons. Rosters are set each season through the player draft.</p>
  </div>
</section>
<section class="wrap section">
  <div class="team-cards">{"".join(cards)}</div>
</section>
'''
    yield ({"title": "Teams · Potomac League", "path": "/teams/", "nav": "teams",
            "description": "The eight Potomac League teams: Brewers, Bunt Cakes, Chili Dogs, Gators, Hot Wings, Rough Riders, Sliders and Yard Dogs."}, index)

    # ---- one page per team ----
    for i, t in enumerate(teams):
        name, slug = t["name"], t["slug"]
        mine = [g for g in games if name in (g["away"], g["home"])]
        home_n = sum(1 for g in mine if g["home"] == name)
        rows = []
        for g in mine:
            is_home = g["home"] == name
            opp = g["away"] if is_home else g["home"]
            rows.append(
                f'<tr><td class="dt">{fmt(g["date"])}</td><td>{esc(g["time"])}</td>'
                f'<td><span class="ha {"home" if is_home else "away"}">{"vs" if is_home else "at"}</span></td>'
                f'<td><a class="opp" href="/teams/{by_name[opp]["slug"]}/"><img src="{by_name[opp]["logo"]}" alt="">{esc(opp)}</a></td>'
                f'<td class="gm">Game {g["game"]}</td></tr>')
        r = stand.get(name)
        last = ""
        if r:
            diff = f'+{r["diff"]}' if r["diff"] > 0 else str(r["diff"])
            last = (f'<div class="stat"><span class="eyebrow">2026 record</span><b class="display">{r["w"]}–{r["l"]}</b><span>{PLAYOFF_2026[name]}</span></div>'
                    f'<div class="stat"><span class="eyebrow">2026 seed</span><b class="display">#{r["seed"]}</b><span>Run differential {diff}</span></div>')
        roster = ROSTERS.get(name)
        if roster:
            roster_html = ('<div class="table-wrap"><table class="stand roster"><thead><tr><th scope="col">#</th><th scope="col" class="team">Player</th><th scope="col">Pos</th><th scope="col" class="team">College</th></tr></thead><tbody>'
                           + "".join(f'<tr><td>{esc(p.get("num", ""))}</td><th scope="row" class="team">{esc(p["name"])}</th><td>{esc(p.get("pos", ""))}</td><td class="team">{esc(p.get("school", ""))}</td></tr>' for p in roster)
                           + '</tbody></table></div>')
        else:
            roster_html = ('<div class="empty"><div><div class="eyebrow red">2027 Roster</div>'
                           '<div class="display">Coming after the draft</div>'
                           f'<p>The {esc(name)} roster will be posted here after the 2027 Player Draft.</p></div>'
                           '<a class="btn btn-navy" href="/players/">Register to play</a></div>')
        prev_t, next_t = teams[i - 1], teams[(i + 1) % len(teams)]
        body = f'''<section class="team-hero">
  <div class="wrap">
    <span class="badge"><img src="{t["logo"]}" alt="{esc(name)} logo"></span>
    <div>
      <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/teams/">Teams</a> <span aria-hidden="true">›</span> {esc(name)}</nav>
      <h1 class="display">{esc(name)}</h1>
      <p>Head coach: <strong>{esc(COACHES.get(name, "TBA"))}</strong></p>
    </div>
  </div>
</section>
<section class="wrap section" style="padding-bottom:0">
  <div class="stats">
    <div class="stat"><span class="eyebrow">2027 schedule</span><b class="display">{len(mine)}</b><span>games · {home_n} home, {len(mine) - home_n} away</span></div>
    <div class="stat"><span class="eyebrow">Opening game</span><b class="display">{fmt(mine[0]["date"])}</b><span>{esc(mine[0]["time"])} · {"vs" if mine[0]["home"] == name else "at"} {esc(mine[0]["home"] if mine[0]["away"] == name else mine[0]["away"])}</span></div>
    {last}
  </div>
</section>
<section class="wrap section">
  <div class="cols">
    <div class="col-main">
      <div>
        <div class="section-head" style="margin-bottom:8px"><h2 class="display">2027 Schedule</h2><a href="/schedule/?team={slug}">Full league schedule →</a></div>
        <p class="note" style="margin:0 0 8px">All games at Capital One Park. Times are Eastern.</p>
        <div class="table-wrap"><table class="team-sched"><thead><tr><th scope="col">Date</th><th scope="col">Time</th><th scope="col"><span class="sr-only">Home or away</span></th><th scope="col">Opponent</th><th scope="col"><span class="sr-only">Game</span></th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
      </div>
    </div>
    <div class="col-side">
      <h2 class="display" style="margin:0 0 16px;font-size:40px;color:var(--navy)">Roster</h2>
      {roster_html}
    </div>
  </div>
  <nav class="team-nav" aria-label="Other teams">
    <a href="/teams/{prev_t["slug"]}/"><img src="{prev_t["logo"]}" alt="">← {esc(prev_t["name"])}</a>
    <a href="/teams/">All teams</a>
    <a href="/teams/{next_t["slug"]}/">{esc(next_t["name"])} →<img src="{next_t["logo"]}" alt=""></a>
  </nav>
</section>
'''
        yield ({"title": f"{name} · Potomac League", "path": f"/teams/{slug}/", "nav": "teams",
                "description": f"The {name} of the Potomac League: 2027 schedule, head coach and roster. Every game at Capital One Park in Tysons, VA."}, body)
