#!/usr/bin/env python3
"""Stamp the shared header/footer into each page.

Edit files in src/, then run:  python3 build.py
Output goes to public/, which is what Cloudflare serves.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
SRC, OUT = ROOT / "src", ROOT / "public"
SITE = "https://potomacleague.com"

ICONS = {
    "IG": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".6" fill="currentColor"/></svg>',
    "X": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M5 4l14 16M19 4L5 20"/></svg>',
    "FB": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M15 3h-3a4 4 0 0 0-4 4v3H5v4h3v7h4v-7h3l1-4h-4V7a1 1 0 0 1 1-1h2z"/></svg>',
}

# Contact emails for /contact/. Leave "" to fall back to the current site's contact page.
INFO = "info@potomacleague.com"
EMAILS = {  # address, optionally with ?subject= so mail to info@ arrives labelled
    "SCOTT": INFO + "?subject=League%20office",
    "LISA": INFO + "?subject=Sponsorship%20and%20accounting",
}

SPONSORS = [
    ("Buchanan Wealth Management", "buchanan.png"), ("6-Tool", "6-tool.png"),
    ("Cheers Sports", "cheers-sports.png"), ("Clark Construction", "clark-construction.png"),
    ("Dr. Goldberg & Associates", "dr-goldberg.png"), ("The Fortessa Store", "fortessa.png"),
    ("Kathleen Flasco, Realtor", "kathleen-flasco.png"), ("Lafayette Federal Credit Union", "lafayette-fcu.png"),
    ("Rate — The Mike Sanchez Team", "rate-mike-sanchez.png"), ("The Dugout", "the-dugout.png"),
    ("Sports Plus", "sports-plus.png"),
]


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def fill(text):
    for k, v in ICONS.items():
        text = text.replace("{{%s}}" % k, v)
    teams = json.loads((OUT / "assets/data/teams.json").read_text())
    grid = "".join(
        f'<a href="/teams/{t["slug"]}/"><span class="badge"><img src="{t["logo"]}" alt="{esc(t["name"])} logo" loading="lazy"></span>{esc(t["name"])}</a>'
        for t in teams)
    sponsors = "".join(
        f'<div><img src="/assets/img/sponsors/{f}" alt="{esc(n)}" loading="lazy"></div>' for n, f in SPONSORS)
    text = text.replace("{{TEAM_GRID}}", grid).replace("{{SPONSORS}}", sponsors)
    for key, addr in EMAILS.items():
        link = (f'<a class="btn btn-sm btn-navy" href="mailto:{addr}">Email</a>' if addr
                else '<a class="btn btn-sm btn-outline" href="https://www.potomacleague.org/contact-us.html">Get in touch</a>')
        text = text.replace("{{EMAIL_%s}}" % key, link)
        label = key.title()
        text = text.replace("{{EMAIL_%s_LABELED}}" % key,
                            f'<a class="btn btn-sm btn-navy" href="mailto:{addr}">Email: {label}</a>' if addr else link)
    return text


def render(meta, body, header, footer):
        nav = meta.get("nav", "")
        head = header.replace(f'data-nav="{nav}"', f'data-nav="{nav}" aria-current="page"') if nav else header
        path = meta["path"]
        html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(meta['title'])}</title>
<meta name="description" content="{esc(meta['description'])}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{esc(meta['title'])}">
<meta property="og:description" content="{esc(meta['description'])}">
<meta property="og:image" content="{SITE}/assets/img/photos/night-game.jpg">
<meta property="og:url" content="{SITE}{path}">
<meta name="theme-color" content="#1f1f5c">
<link rel="icon" type="image/png" href="/assets/img/favicon-32.png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/site.css">
</head>
<body>
{head}<main id="main">
{body}</main>
{footer}</body>
</html>
"""
        return fill(html)


def write(path, html, urls):
        if path.endswith(".html"):
            dest = OUT / path.strip("/")
        else:
            dest = OUT / ("index.html" if path == "/" else path.strip("/") + "/index.html")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html)
        if not path.endswith(".html"):
            urls.append(path)
        print("built", dest.relative_to(ROOT))


def main():
    header = (SRC / "partials/header.html").read_text()
    footer = (SRC / "partials/footer.html").read_text()
    urls = []
    for page in sorted((SRC / "pages").glob("*.html")):
        raw = page.read_text()
        m = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S)
        meta = dict(line.split(": ", 1) for line in m.group(1).splitlines())
        write(meta["path"], render(meta, m.group(2), header, footer), urls)
    import teams as team_pages
    for meta, body in list(team_pages.pages(OUT)) + list(team_pages.all_league(OUT)):
        write(meta["path"], render(meta, body, header, footer), urls)
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")


if __name__ == "__main__":
    main()
