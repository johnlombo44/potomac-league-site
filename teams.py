"""Generates the Teams index and one page per team, from the data files.

Edit the COACHES / NOTES below, or the JSON in public/assets/data/, then run build.py.
Rosters stay empty until the 2027 Player Draft; add players to ROSTERS when they're set.
"""
import datetime
import json

COACHES = {  # head coaches, confirmed for 2027
    "Brewers": "Carson Carroll", "Bunt Cakes": "Ky Parrott", "Chili Dogs": "Robbie Robeson",
    "Gators": "Dane Pototsky", "Hot Wings": "Morgan Spencer", "Rough Riders": "Mitch Mendler",
    "Sliders": "Anthony Felt", "Yard Dogs": "Jeffrey Rabberman",
}

# Add players after the draft, e.g. "Hot Wings": [{"num": "12", "name": "Pat Smith", "pos": "RHP", "school": "Georgetown"}]
ROSTERS = {}

# 2026 team sponsors (from the old site; Hot Wings confirmed by John)
TEAM_SPONSORS = {
    "Brewers": ("Lafayette Federal Credit Union", "lafayette-fcu.png", "https://www.lfcu.org/"),
    "Bunt Cakes": ("Dr. Goldberg & Associates", "dr-goldberg.png", "https://www.drgoldberg.org/"),
    "Chili Dogs": ("Cheers Sports", "cheers-sports.png", "https://cheerssports.com/"),
    "Hot Wings": ("Clark Construction", "clark-construction.png", "https://www.clarkconstruction.com/"),
    "Rough Riders": ("The Fortessa Store", "fortessa.png", ""),
    "Sliders": ("Buchanan Wealth Management", "buchanan.png", "https://www.buchananwealth.com/"),
    "Yard Dogs": ("Sports Plus", "sports-plus.png", "https://sportsplusteam.com/"),
}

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
    al = {t["team"]: t["players"] for t in json.loads((data / "all-league-2026.json").read_text())["teams"]}
    by_name = {t["name"]: t for t in teams}
    r26 = json.loads((data / "rosters-2026.json").read_text())["teams"]
    YR = {"Freshman": "Fr", "Sophomore": "So", "Junior": "Jr", "Senior": "Sr"}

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
  <a class="al-promo" href="/all-league/"><span class="eyebrow" style="color:var(--sky)">2026 Honors</span><span class="display">All-Potomac League</span><span>See the 38 players selected →</span></a>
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
        picks = al.get(name, [])
        honors_html = ""
        if picks:
            honors_html = ('<div class="team-honors"><div class="eyebrow red">2026 All-Potomac League</div>'
                           f'<h3 class="display">{len(picks)} {"selection" if len(picks) == 1 else "selections"}</h3><ul class="honorees compact">'
                           + "".join(f'<li class="honoree">{college_badge(p["college"])}<span><span class="pn">{esc(p["name"])}</span><span class="pc">{sub_line(p)}</span></span></li>' for p in picks)
                           + '</ul><a href="/all-league/">Full All-Potomac League team →</a></div>')
        sp = TEAM_SPONSORS.get(name)
        sponsor_html = ""
        if sp:
            img = f'<img src="/assets/img/sponsors/{sp[1]}" alt="{esc(sp[0])}" loading="lazy">'
            inner = f'<a href="{sp[2]}" target="_blank" rel="noopener">{img}</a>' if sp[2] else img
            sponsor_html = f'<div class="team-sponsor"><span class="eyebrow">Team sponsor</span>{inner}<span class="tsn">{esc(sp[0])}</span></div>'
        last_roster = r26.get(name, [])
        roster26_html = ""
        if last_roster:
            al_names = {p["name"] for p in picks}
            def star(n):
                return ' <span class="al-star" title="2026 All-Potomac League" aria-label="2026 All-Potomac League">★</span>' if n in al_names or n.replace("Alexander ", "Alex ") in al_names else ""
            rows26 = "".join(
                f'<tr><td>{esc(p["num"])}</td><th scope="row" class="team"><span class="rn">{esc(p["name"])}{star(p["name"])}</span>'
                f'<span class="rs">{esc(p["college"] or "College TBD")}{" · " + esc(p["hs"]) if p["hs"] else ""}</span></th>'
                f'<td>{YR.get(p["year"], "")}</td></tr>' for p in last_roster)
            roster26_html = (f'<details class="roster26" id="roster-2026"><summary><span class="eyebrow red">2026 season</span><span class="display">2026 Roster</span><span class="cnt">{len(last_roster)} players</span></summary>'
                             '<div class="table-wrap"><table class="stand roster"><thead><tr><th scope="col">#</th><th scope="col" class="team">Player · College · High school</th><th scope="col">Yr</th></tr></thead>'
                             f'<tbody>{rows26}</tbody></table></div><p class="note" style="margin:8px 0 0">★ 2026 All-Potomac League</p></details>')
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
      {sponsor_html}
      <h2 class="display" style="margin:0 0 16px;font-size:40px;color:var(--navy)">Roster</h2>
      {roster_html}
      {honors_html}
      {roster26_html}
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


# ---- All-Potomac League honors ----
COLLEGE_ABBR = {
    "Ferrum College": "FER", "Denison University": "DEN", "Washington and Lee University": "W&L",
    "North Central Texas College": "NCTC", "Montgomery College": "MC", "Christopher Newport University": "CNU",
    "Methodist University": "MU", "Marymount University": "MAR", "Bridgewater College": "BC",
    "Roanoke College": "ROA", "Eastern University": "EU", "Salisbury University": "SAL",
    "University of Lynchburg": "LYN", "Northampton Community College": "NCC", "Eastern Mennonite University": "EMU",
    "Georgetown University": "GU", "Shenandoah University": "SHEN", "Catholic University": "CUA",
    "East Tennessee State University": "ETSU", "Shippensburg University": "SHIP", "Randolph-Macon College": "R-MC",
    "University of Mary Washington": "UMW", "Macalester College": "MAC", "James Madison University": "JMU",
    "Hagerstown Community College": "HCC",
}
# Optional college logo files in public/assets/img/colleges/<file>; badge falls back to the abbreviation.
COLLEGE_LOGOS = {
    "Bridgewater College": "bridgewater.png",
    "Catholic University": "catholic.png",
    "Christopher Newport University": "cnu.png",
    "Denison University": "denison.png",
    "East Tennessee State University": "etsu.png",
    "Eastern Mennonite University": "eastern-mennonite.png",
    "Eastern University": "eastern.png",
    "Ferrum College": "ferrum.png",
    "Georgetown University": "georgetown.png",
    "Hagerstown Community College": "hagerstown.png",
    "James Madison University": "jmu.png",
    "Macalester College": "macalester.png",
    "Marymount University": "marymount.png",
    "Montgomery College": "montgomery.png",
    "North Central Texas College": "nctc.png",
    "Northampton Community College": "northampton.png",
    "Randolph-Macon College": "randolph-macon.png",
    "Roanoke College": "roanoke.png",
    "Salisbury University": "salisbury.png",
    "Shenandoah University": "shenandoah.png",
    "Shippensburg University": "shippensburg.png",
    "University of Lynchburg": "lynchburg.png",
    "University of Mary Washington": "mary-washington.png",
    "Washington and Lee University": "wl.png",
}


def sub_line(p):
    bits = []
    if p.get("pos"):
        bits.append(f'<span class="ppos">{esc(p["pos"])}</span>')
    if p.get("college"):
        bits.append(esc(p["college"]))
    return " · ".join(bits) or "&nbsp;"


def college_badge(college):
    if not college:
        return '<span class="cbadge empty" aria-hidden="true">–</span>'
    logo = COLLEGE_LOGOS.get(college)
    if logo:
        return f'<span class="cbadge logo"><img src="/assets/img/colleges/{logo}" alt="{esc(college)} logo"></span>'
    return f'<span class="cbadge" aria-hidden="true">{esc(COLLEGE_ABBR.get(college, college[:3].upper()))}</span>'


def all_league(out):
    data = json.loads((out / "assets/data/all-league-2026.json").read_text())
    teams = {t["name"]: t for t in json.loads((out / "assets/data/teams.json").read_text())}
    total = sum(len(t["players"]) for t in data["teams"])
    colleges = {p["college"] for t in data["teams"] for p in t["players"] if p["college"]}
    blocks = []
    for t in data["teams"]:
        info = teams[t["team"]]
        cards = "".join(
            f'<li class="honoree">{college_badge(p["college"])}<span><span class="pn">{esc(p["name"])}</span>'
            f'<span class="pc">{sub_line(p)}</span></span></li>' for p in t["players"])
        blocks.append(
            f'<section class="al-team" id="{info["slug"]}"><div class="al-head"><span class="badge"><img src="{info["logo"]}" alt=""></span>'
            f'<h2 class="display"><a href="/teams/{info["slug"]}/">{esc(t["team"])}</a></h2><span class="al-count">{len(t["players"])} selections</span></div>'
            f'<ul class="honorees">{cards}</ul></section>')
    body = f'''<section class="al-hero">
  <div class="wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/teams/">Teams</a> <span aria-hidden="true">›</span> All-Potomac League</nav>
    <div class="eyebrow" style="color:var(--sky);margin-top:14px">2026 Honors</div>
    <h1 class="display">All-Potomac League</h1>
    <p>Congratulations to the {total} players selected to the 2026 All-Potomac League team, recognizing the best performers across all eight clubs this summer at Capital One Park.</p>
    <div class="al-stats"><div><b class="display">{total}</b><span>players honored</span></div><div><b class="display">8</b><span>teams represented</span></div><div><b class="display">{len(colleges)}</b><span>colleges represented</span></div></div>
  </div>
</section>
<nav class="jump wrap" aria-label="Teams">{"".join(f'<a href="#{teams[t["team"]]["slug"]}">{esc(t["team"])}</a>' for t in data["teams"])}</nav>
<div class="wrap section al-grid">{"".join(blocks)}</div>
<section class="wrap section" style="padding-top:0">
  <div class="cta-panel">
    <div><div class="eyebrow" style="color:var(--sky)">Your summer starts here</div><h2 class="display" style="font-size:36px">Play in the Potomac League</h2><p>2027 registration is open for college players.</p></div>
    <a class="btn btn-white" href="/players/">Player information</a>
  </div>
</section>
'''
    yield ({"title": "2026 All-Potomac League · Potomac League", "path": "/all-league/", "nav": "teams",
            "description": f"The {total} players selected to the 2026 All-Potomac League team, by team and college."}, body)
