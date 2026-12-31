#!/usr/bin/env python3
"""Builds the website: reads data/*.json, writes plain HTML into docs/.
Needs only Python 3 (no packages).   Run:  python3 build.py
"""
import json, re, shutil, sys, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
PREVIEW = "--preview" in sys.argv          # preview copies ask search engines to stay away
load = lambda n: json.loads((ROOT / "data" / f"{n}.json").read_text(encoding="utf-8"))
site, people, pubs, news, research, equipment = map(load, ("site", "people", "publications", "news", "research", "equipment"))
e = lambda s: html.escape(str(s or ""), quote=True)

NAV = [("index", "Home"), ("research", "Research"), ("publications", "Publications"), ("team", "Team"),
       ("capabilities", "Capabilities"), ("teaching", "Teaching"), ("news", "News"), ("about", "About")]
AREAS = {r["id"]: r["title"] for r in research}
TYPES = {"journal": "Journal article", "conference": "Conference paper", "patent": "Patent",
         "thesis": "Dissertation", "report": "Report", "preprint": "Preprint"}

def page(slug, title, desc, body, wide_hero=""):
    home = slug == "index"
    full = f'{site["name"]} | {site["group"]}' if home else f'{title} | {site["short_name"]}'
    nav = "".join(f'<a href="{s}.html"{" aria-current=page" if s == slug else ""}>{t}</a>' for s, t in NAV)
    canon = f'{site["url"]}/' + ("" if home else f"{slug}.html")
    extra = '<meta name="robots" content="noindex">' if PREVIEW else ""
    if PREVIEW and home:
        extra += ('<meta name="claude:search" content="Preview of a university research lab website: research areas, publications list with search, '
                  'team and alumni, facilities and equipment, teaching, and news. Opening video of lab experiments, white pages, red accents. A multi-page academic lab homepage.">')
    if home:
        extra += '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "Person", "name": "Daniel R. Cuppoletti", "honorificPrefix": "Dr.",
            "jobTitle": "Associate Professor", "worksFor": {"@type": "ResearchOrganization", "name": site["name"], "alternateName": site["full_name"]}, "url": site["url"], "sameAs": [site["scholar"], site["linkedin"]],
            "affiliation": {"@type": "CollegeOrUniversity", "name": "University of Cincinnati"}}) + "</script>"
    head = wide_hero or f'<header class="band title"><h1>{e(title)}</h1><p class="lead">{e(desc)}</p></header>'
    (OUT / f"{slug}.html").write_text(f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{e(full)}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{site["url"]}/assets/img/laser.jpg"><meta property="og:type" content="website">
{extra}
<link rel="icon" href="assets/img/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/style.css">
</head>
<body class="{slug}">
<a class="skip" href="#main">Skip to content</a>
<div class="bar"><a class="brand" href="index.html">{e(site["name"])} <span>Cuppoletti Research Group</span></a><nav aria-label="Main">{nav}</nav></div>
<main id="main">
{head}
{body}
</main>
<footer class="band">
<div><strong>{e(site["name"])}</strong><p>{e(site["full_name"])}</p><p>{e(site["department"])}<br>{e(site["address"])}</p></div>
<div><strong>Contact</strong><p>{e(site["director"])}<br>{e(site["office"])}<br><a href="mailto:{site["email"]}">{site["email"]}</a><br>{e(site["phone"])}</p></div>
<div><strong>Elsewhere</strong><p><a href="{e(site["scholar"])}">Google Scholar</a><br><a href="{e(site["linkedin"])}">LinkedIn</a><br><a href="{e(site["amp_lab"])}">AMP Lab at UC Digital Futures</a></p></div>
</footer>
</body>
</html>
''', encoding="utf-8")

# ---- publications -------------------------------------------------------
students = {}
for group in ("current", "alumni", "undergraduates"):
    for p in people[group]:
        first, last = p["name"].split(" ", 1)
        students[(p.get("cite_first", first)[0], last)] = p["name"]

def author(a):
    parts = re.match(r"((?:\S\. )+)(.+)", a)
    if a == "D. R. Cuppoletti":
        return f"<span class=pi>{e(a)}</span>"
    if parts and (parts[1][0], parts[2]) in students:
        return f"<b>{e(a)}</b>"
    return e(a)

def pub(p):
    url = "https://doi.org/" + p["doi"] if p.get("doi") else p.get("url", "")
    t = f'<a href="{e(url)}">{e(p["title"])}</a>' if url else e(p["title"])
    who = f'<span class="who">{", ".join(map(author, p["authors"]))}</span>' if p["authors"] else ""
    venue = e(p["venue"])
    if p["type"] == "journal":
        venue = re.sub(r"^(\D+?)(?= \d|$)", r"<cite>\1</cite>", venue)
    kind = "" if p["type"] in ("journal", "conference") else f' <span class="kind">{TYPES[p["type"]]}</span>'
    return f'<li data-t="{p["type"]}" data-a="{" ".join(p["areas"])}"><span class="ttl">{t}</span>{who}<span class="ven">{venue}{kind}</span></li>'

def pub_page():
    n = lambda *k: sum(p["type"] in k for p in pubs)
    years = sorted({p["year"] for p in pubs if p["year"]}, reverse=True)
    out = []
    for y in years + [None]:
        items = [p for p in pubs if p["year"] == y]
        if items:
            out.append(f'<section class="year"><h2>{y or "Preprint"}</h2><ul>{"".join(map(pub, items))}</ul></section>')
    opts = "".join(f'<option value="{k}">{e(v)}</option>' for k, v in AREAS.items())
    body = f'''<div class="band pubs">
<form id="filter" hidden>
<label>Search<input id="q" type="search" placeholder="Title, author, or venue"></label>
<label>Research area<select id="area"><option value="">All areas</option>{opts}</select></label>
<label>Type<select id="type"><option value="">All types</option><option value="journal">Journal articles</option><option value="conference">Conference papers</option><option value="other">Patent, reports, and other</option></select></label>
<p id="count" role="status"></p>
</form>
<p class="note">Names in bold are current and former lab students. Citation counts are on <a href="{e(site["scholar"])}">Google Scholar</a>.</p>
{"".join(out)}
</div>
<script src="assets/publications.js"></script>'''
    page("publications", "Publications", f'{n("journal")} journal articles and {n("conference")} conference papers and abstracts since {min(years)}, with a patent, a dissertation, and other work.', body)

# ---- team ---------------------------------------------------------------
def initials(n): return "".join(w[0] for w in n.replace("'", "").split())[:2]
def face(p):
    if p.get("photo"): return f'<img src="assets/img/{p["photo"]}" alt="" width="96" height="96" loading="lazy">'
    return f'<span class="ph" aria-hidden="true">{initials(p["name"])}</span>'
def person(p, when):
    deg = p["degree"] + (f', {when}' if when else "") + (f' ({p["note"]})' if p.get("note") else "")
    r = f'<p>{e(p["research"])}</p>' if p.get("research") else ""
    now = f'<p class="now">Now: {e(p["now"])}</p>' if p.get("now") else ""
    if p.get("thesis_url"):
        kind = "MS thesis" if p.get("started") else "dissertation" if p["degree"] == "PhD" else "thesis"
        r += f'<p><a href="{e(p["thesis_url"])}" target="_blank" rel="noopener" aria-label="Read the {kind} by {e(p["name"])} on OhioLINK">Read the {kind}</a></p>'
    return f'<li>{face(p)}<div><h3>{e(p["name"])}</h3><p class="deg">{e(deg)}</p>{r}{now}</div></li>'

def team_page():
    cur, al = people["current"], people["alumni"]
    grid = lambda L, k, pre="": "".join(person(p, pre + p[k] if p.get(k) else "") for p in L)
    g = lambda d: [p for p in al if p["degree"] == d]
    ug = "".join(f'<li><b>{e(p["name"])}</b> <span>{e(", ".join(x for x in (p.get("program"), p.get("when")) if x))}</span></li>' for p in people["undergraduates"])
    body = f'''<section class="band lead-pi"><img src="assets/img/cuppoletti.jpg" alt="Dr. Daniel R. Cuppoletti" width="240" height="240"><div><h2>{e(site["director"])}</h2><p>Associate Professor and lab director. Research in hypersonics, propulsion, aeroacoustics, and laser diagnostics. <a href="about.html">Biography, awards, and service</a></p></div></section>
<section class="band"><h2>Current graduate students</h2><ul class="people">{grid(cur, "started", "since ")}</ul></section>
<section class="band tint"><h2>PhD alumni</h2><ul class="people">{grid(g("PhD"), "completed")}</ul>
<h2>MS alumni</h2><ul class="people">{grid(g("MS"), "completed")}</ul>
<h2>MEng alumni</h2><ul class="people small">{grid(g("MEng"), "completed")}</ul></section>
<section class="band"><h2>Undergraduate researchers</h2><p>Undergraduates join through UC programs such as Protégé and WISE, co-op placements, and direct research with the lab.</p><ul class="ug">{ug}</ul></section>'''
    page("team", "Team", f'{len(cur)} graduate students work in the lab today, and {len(al)} have completed degrees.', body)

# ---- other pages --------------------------------------------------------
def video(name, cap):
    return f'<figure><video src="assets/video/{name}.mp4" poster="assets/img/{name}-poster.jpg" controls muted loop playsinline preload="none"></video><figcaption>{e(cap)}</figcaption></figure>'

# ---- opening banners: the video is on Home, the photo is on Research
PHOTO = '<img src="assets/img/laser.jpg" alt="Green laser light revealing swirling smoke around a propeller on a test stand">'
FILM = '<video id="banner" muted loop playsinline preload="none" poster="assets/img/research-banner-poster.jpg" aria-hidden="true" tabindex="-1"><source src="assets/video/research-banner.mp4" type="video/mp4"></video>'
FILM_BUTTON = '<button id="film" type="button" hidden>Pause video</button><script src="assets/film.js" defer></script>'

def research_page():
    out = []
    for i, r in enumerate(research):
        rel = [p for p in pubs if r["id"] in p["areas"] and p["year"]][:4]
        sp = f'<p class="spon"><b>Supported by</b> {e(r["sponsors"])}</p>' if r["sponsors"] else ""
        out.append(f'''<section class="band area{" tint" if i % 2 else ""}" id="{r["id"]}"><div class="pic"><img src="assets/img/{r["image"]}" alt="{e(r["alt"])}" loading="lazy"></div>
<div class="txt"><h2>{e(r["title"])}</h2><p class="lead">{e(r["lead"])}</p><p>{e(r["body"])}</p>{sp}</div>
<div class="rel"><h3>Recent papers</h3><ul>{"".join(map(pub, rel))}</ul></div></section>''')
    vids = (video("cavity-decay", "Ethylene fuel in a cavity, by high-speed infrared absorption imaging.")
            + video("slot-injection", "Detonation injected through a slot into a cavity in high-speed crossflow.")
            + video("slot-chemi", "CH* emission from a detonation wave exhausting from a slot into a cavity.")
            + video("co2-pulsed", "Pulsed carbon dioxide injection, by high-speed infrared absorption imaging."))
    desc = "We study hypersonics, propulsion, and aeroacoustics, with laser diagnostics and simulation, for faster flight, better engines, and quieter aircraft."
    hero = f'''<header class="hero still">{PHOTO}<div><h1>Research</h1><p>{e(desc)}</p></div></header>'''
    page("research", "Research", desc,
         "".join(out) + f'<section class="band dark"><h2>See the flow</h2><div class="vids">{vids}</div></section>', hero)

def static(slug, title, desc, **fill):
    body = (ROOT / "pages" / f"{slug}.html").read_text(encoding="utf-8")
    for k, v in fill.items(): body = body.replace("{{" + k + "}}", v)
    page(slug, title, desc, body)

def equip(g):
    note = f'<p>{e(g["text"])}</p>' if g.get("text") else ""
    return f'<li><div><h3>{e(g["title"])}</h3>{note}</div><ul>{"".join(f"<li>{e(i)}</li>" for i in g["items"])}</ul></li>'

def item(n):
    t = f'<a href="{e(n["url"])}">{e(n["title"])}</a>' if n.get("url") else e(n["title"])
    src = f', {e(n["source"])}' if n.get("source") else ""
    return f'<li><p class="date">{e(n["date"])}{src}</p><h3>{t}</h3><p>{e(n["text"])}</p></li>'

def home():
    hero = f'''<header class="hero film">{FILM}<div><h1>{e(site["name"])}</h1><p class="full-name">{e(site["full_name"])}</p><p>{e(site["description"])}</p><p class="go"><a href="research.html">Explore the research</a><a href="team.html">Meet the team</a></p></div>{FILM_BUTTON}</header>'''
    areas = "".join(f'<li><a href="research.html#{r["id"]}"><img src="assets/img/{r["image"]}" alt="" loading="lazy"><h3>{e(r["title"])}</h3></a><p>{e(r["lead"])}</p></li>' for r in research)
    placed = "".join(f'<li><b>{e(p["name"])}</b><span>{e(p["degree"])}</span><span>{e(p["now"])}</span></li>' for p in people["alumni"] if p.get("now"))
    recent = "".join(map(pub, [p for p in pubs if p["type"] == "journal"][:4]))
    body = f'''<section class="band"><h2>What we study</h2><ul class="areas">{areas}</ul></section>
<section class="band tint grads"><div><h2>Where our graduates go</h2><p>{len(people["alumni"])} graduate students have completed degrees in the lab.</p><p><a href="team.html">See the whole team</a></p></div><ul class="placed">{placed}</ul></section>
<section class="band two"><div><h2>Recent journal articles</h2><ul class="plist">{recent}</ul><p><a href="publications.html">All publications</a></p></div><div><h2>News</h2><ul class="news">{"".join(map(item, news[:4]))}</ul><p><a href="news.html">All news</a></p></div></section>'''
    page("index", "Home", site["description"], body, hero)

if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
shutil.copytree(ROOT / "assets", OUT / "assets")
home(); research_page(); pub_page(); team_page()
static("capabilities", "Capabilities", "Purpose-built facilities, and the lasers, cameras, and sensors to see inside the flow.", equipment="".join(map(equip, equipment)))
# the page used to be called Facilities: keep old links working
(OUT / "facilities.html").write_text('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Moved to Capabilities</title><meta name="robots" content="noindex"><link rel="canonical" href="' + site["url"] + '/capabilities.html"><meta http-equiv="refresh" content="0; url=capabilities.html"></head><body><p>This page is now <a href="capabilities.html">Capabilities</a>.</p></body></html>\n', encoding="utf-8")
static("teaching", "Teaching", "Courses that connect theory to real hardware and real data.")
static("about", "Dr. Daniel R. Cuppoletti", "Associate Professor of Aerospace Engineering at the University of Cincinnati, and director of the ALPHA Lab.")
page("news", "News", "Graduations, awards, and press coverage.", f'<section class="band"><ul class="news full">{"".join(map(item, news))}</ul></section>')
page("404", "Page not found", "That page does not exist. Use the menu above to find what you need.", "")
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(
    f'<url><loc>{site["url"]}/{"" if s == "index" else s + ".html"}</loc></url>' for s, _ in NAV) + "</urlset>\n")
(OUT / "robots.txt").write_text(f'User-agent: *\nAllow: /\nSitemap: {site["url"]}/sitemap.xml\n')
(OUT / ".nojekyll").write_text("")
if not PREVIEW:
    if site.get("domain_connected"): (OUT / "CNAME").write_text(site["url"].split("//")[1] + "\n")   # tells GitHub Pages the domain
print("Built", len(list(OUT.glob("*.html"))), "pages,", len(pubs), "publications")
