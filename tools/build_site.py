#!/usr/bin/env python3
"""Build the static pages from tools/src/*.html, data/work.json and data/claims.json.

  python3 tools/build_site.py          # write pages
  python3 tools/build_site.py --posts  # also re-wrap blog/*.html in the shared rail, head and footer

Numbers: write {{c:claim_id}} in a source file. The value and its data-claim marker come
from data/claims.json, so tools/check_claims.py can check every number on a page.
"""
import json, re, sys, html, pathlib, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "src"
SITE = "https://abikhn.me"
WORK = json.loads((ROOT / "data" / "work.json").read_text())
CLAIMS = {k: v for k, v in json.loads((ROOT / "data" / "claims.json").read_text()).items() if not k.startswith("_")}
ASOF = "21 Dec 2026"
NAV = [("Research", "/research.html"), ("GPU", "/gpu.html"), ("Open source", "/open-source.html"),
       ("Animals", "/animals.html"), ("Log", "/log/")]
OG_IMAGE = SITE + "/pf.jpg"
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
        "%3Crect width='32' height='32' fill='%232B2B29'/%3E%3Cpath d='M8 24 16 7l8 17' fill='none' "
        "stroke='%23F2EEE6' stroke-width='3'/%3E%3Cpath d='M11 19h10' stroke='%23F2EEE6' stroke-width='3'/%3E%3C/svg%3E")

def esc(s):
    return html.escape(s, quote=True)

def ascii_meta(s):
    for a, b in (("\u2014", " - "), ("\u2013", "-"), ("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'), ("\u201d", '"'), ("\u2192", "to"), ("\u00a0", " ")):
        s = s.replace(a, b)
    return s.encode("ascii", "ignore").decode()

def head_meta(title, desc, path, extra=""):
    t = esc(ascii_meta(title)); d = esc(ascii_meta(desc)); u = SITE + path
    return (f'<!--meta-->\n<title>{t}</title>\n<meta name="description" content="{d}">\n'
            f'<link rel="canonical" href="{u}">\n<meta property="og:type" content="website">\n'
            f'<meta property="og:site_name" content="Abid Khan">\n<meta property="og:title" content="{t}">\n'
            f'<meta property="og:description" content="{d}">\n<meta property="og:url" content="{u}">\n'
            f'<meta property="og:image" content="{OG_IMAGE}">\n<meta name="twitter:card" content="summary">\n'
            f'<meta name="twitter:title" content="{t}">\n<meta name="twitter:description" content="{d}">\n'
            f'<meta name="twitter:image" content="{OG_IMAGE}">\n{extra}<!--/meta-->')

HEAD_STATIC = ('<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
               '<meta name="color-scheme" content="light dark">\n'
               f'<link rel="icon" href="{ICON}">\n'
               '<link rel="preload" href="/fonts/familjen-grotesk.woff2" as="font" type="font/woff2" crossorigin>\n'
               '<link rel="stylesheet" href="/css/site.css">')

def rail(active=""):
    links = "".join(f'<a href="{h}"{" aria-current=page" if h == active else ""}>{n}</a>' for n, h in NAV)
    return ('<!--rail-->\n<a class="skip" href="#main">Skip to content</a>\n<header class="rail"><div class="rail-in">'
            f'<a class="name" href="/">Abid Khan</a><nav aria-label="Main">{links}</nav></div>'
            '<div class="rail-ticker mono" data-ticker>last merged: loading the ledger</div></header>\n<!--/rail-->')

def foot():
    return ('<!--foot-->\n<footer class="foot"><div class="wrap"><nav aria-label="Elsewhere">'
            '<a href="/Abid-Khan-CV.pdf">CV</a><a href="https://github.com/LarytheLord">GitHub</a>'
            '<a href="https://linkedin.com/in/abikhn">LinkedIn</a><a href="https://x.com/larysonlawliet">X</a>'
            '<a class="mail" href="/Abid-Khan-CV.pdf" data-u="llawlietbagsum" data-d="gmail.com">Email</a></nav>'
            '<nav aria-label="More rooms"><a href="/builds.html">Builds</a><a href="/community.html">Community</a>'
            '<a href="/garage.html">Garage</a></nav>'
            f'<p class="sp">Counts and dates on this site were checked on {ASOF}. Every number has a source in data/claims.json.</p>'
            '</div></footer>\n<script src="/js/site.js" defer></script>\n<!--/foot-->')

# ---------- macros ----------
def claim(m):
    k = m.group(1)
    if k not in CLAIMS:
        raise SystemExit(f"unknown claim id: {k}")
    return f'<span class="n" data-claim="{k}">{esc(CLAIMS[k]["value"])}</span>'

def sub_claims(s):
    return re.sub(r"\{\{c:([a-z0-9_]+)\}\}", claim, s)

def status_class(s):
    return "s-" + s.replace(" ", "-")

def proof_html(p):
    if p.get("url"):
        return f'<a href="{esc(p["url"])}">{esc(p["label"])}</a>'
    return esc(p["label"])

def tag_html(i, compact=False, now_ok=True):
    cls = f'tag w-{i.get("size","mid")} {status_class(i["status"])}' + (" now" if (i.get("now") and now_ok) else "")
    body = sub_claims(i["short"] if compact and i.get("short") else i["blurb"])
    return (f'<article class="{cls}" id="{i["id"]}"><h3>{esc(i["name"])}</h3><dl>'
            f'<dt>status</dt><dd><i class="dot"></i>{esc(i["status"])}</dd><dt>since</dt><dd>{esc(i["since"])}</dd>'
            f'<dt>proof</dt><dd>{proof_html(i["proof"])}</dd></dl><p>{body}</p></article>')

UNITS = {"thin": 1, "mid": 2, "wide": 3}
def shelves(zone):
    items = [i for i in WORK["items"] if i["zone"] == zone]
    rows, cur, used = [], [], 0
    for i in items:
        u = UNITS[i.get("size", "mid")]
        if cur and used + u > 6:
            rows.append(cur); cur, used = [], 0
        cur.append(i); used += u
    if cur: rows.append(cur)
    return "\n".join('<div class="shelf">' + "".join(tag_html(i, now_ok=False) for i in r) + "</div>" for r in rows)

def bench():
    items = [i for i in WORK["items"] if i.get("bench")]
    return '<div class="bench-row">' + "".join(tag_html(i, compact=True).replace(f'w-{i.get("size","mid")} ', "") for i in items) + "</div>"

def peek(zone, n):
    items = [i for i in WORK["items"] if i["zone"] == zone][:n]
    return '<ul class="peek">' + "".join(
        f'<li><span class="{status_class(i["status"])}"><i class="dot"></i>{esc(i["status"])}</span><span>{esc(i["name"])}</span></li>' for i in items) + "</ul>"

def slot(kind, text):
    cls = "slot photo" if kind == "photo" else "slot"
    note = ("his own photo goes here" if kind == "photo" else "his handwriting, scanned to SVG, goes here")
    return f'<!-- SLOT {kind}: {note}. Do not fill with stock or generated images. -->\n<div class="{cls}" role="note">{esc(text)}</div>'

def macros(s):
    s = sub_claims(s)
    s = re.sub(r"\{\{shelves:(\w+)\}\}", lambda m: shelves(m.group(1)), s)
    s = re.sub(r"\{\{bench\}\}", lambda m: bench(), s)
    s = re.sub(r"\{\{peek:(\w+):(\d+)\}\}", lambda m: peek(m.group(1), int(m.group(2))), s)
    s = re.sub(r"\{\{ledger:(\d+)\}\}", lambda m: f'<div data-ledger="{m.group(1)}"><p class="ledger-note">The ledger fills from data/ledger.json. It needs JavaScript.</p></div>', s)
    s = re.sub(r"\{\{slot:(\w+)\|([^}]*)\}\}", lambda m: slot(m.group(1), m.group(2)), s)
    s = s.replace("{{subnav}}", subnav())
    return s

def subnav():
    z = WORK["zones"]
    return '<nav class="subnav mono" aria-label="Other rooms">' + "".join(
        f'<a href="/{v["page"]}">{esc(v["name"])}</a>' for v in z.values()) + "</nav>"

def parse_src(path):
    raw = path.read_text()
    head, body = raw.split("\n---\n", 1)
    meta = dict(l.split(": ", 1) for l in head.strip().splitlines())
    return meta, body

def page(meta, body):
    active = meta.get("active", "")
    cls = meta.get("class", "")
    robots = '<meta name="robots" content="noindex">\n' if meta.get("noindex") else ""
    return ("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n" + HEAD_STATIC + "\n" + robots +
            head_meta(meta["title"], meta["desc"], meta["path"]) + "\n</head>\n"
            f'<body class="{cls}">\n' + (rail(active) if not meta.get("norail") else "") +
            f'\n<main id="main">\n{macros(body)}\n</main>\n' + (foot() if not meta.get("norail") else '<script src="/js/site.js" defer></script>') +
            "\n</body>\n</html>\n")

def build_pages():
    out = []
    for p in sorted(SRC.glob("*.html")):
        meta, body = parse_src(p)
        if "{{logentries}}" in body:
            body = body.replace("{{logentries}}", log_entries())
        dest = ROOT / meta["out"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page(meta, body))
        out.append(meta["out"])
    return out

# ---------- log ----------
POSTS = [  # file, shown date, sort key
    ("gsoc-milestone-5-permdisp-gpu-condensed", "7 Dec 2026", "2026-12-07"),
    ("gsoc-skbio-permanova-mantel-gpu", "Jul 2026", "2026-07-12b"),
    ("gsoc-milestone-2-cpu-numba-complete", "Jul 2026", "2026-07-12a"),
    ("gsoc-milestone-1-cpu-numba-first-week", "Jul 2026", "2026-07-12"),
    ("gsoc-skbio-gpu-array-api", "Jul 2026", "2026-07-07"),
    ("gsoc-scikit-bio-numba", "May 2026", "2026-05-07g"),
    ("oss-contributions", "May 2026", "2026-05-07f"),
    ("recent-github-work", "May 2026", "2026-05-07e"),
    ("research-roadmap", "May 2026", "2026-05-07d"),
    ("open-permit", "May 2026", "2026-05-07c"),
    ("afog", "May 2026", "2026-05-07b"),
    ("adventurers-guild", "May 2026", "2026-05-07a"),
    ("knight-medicare", "May 2026", "2026-05-06z"),
    ("open-paws-india", "May 2026", "2026-05-06y"),
    ("rag-chatbot", "May 2026", "2026-05-06x"),
    ("gemini-ambassador", "May 2026", "2026-05-06w"),
    ("lunabot", "May 2026", "2026-05-06v"),
    ("infrastructure", "May 2026", "2026-05-06u"),
    ("building-in-public", "May 2026", "2026-05-06t"),
    ("claude-code", "May 2026", "2026-05-06s"),
]

def post_info(slug):
    t = (ROOT / "blog" / f"{slug}.html").read_text()
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", t[t.find('post-hero'):], re.S)
    lead = re.search(r'class="post-hero-lead">(.*?)</p>', t, re.S)
    strip = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
    return strip(h1.group(1)) if h1 else slug, strip(lead.group(1)) if lead else ""

def log_entries():
    rows = []
    for i, (slug, shown, _) in enumerate(POSTS):
        title, lead = post_info(slug)
        lead = lead if len(lead) < 190 else lead[:187].rsplit(" ", 1)[0] + "..."
        # titles only: the old posts hold numbers that are not in claims.json, so their lead text stays on the post pages
        rows.append(f'<li style="--i:{i}"><time>{esc(shown)}</time><div><h3><a href="/blog/{slug}.html">{html.escape(title).encode("ascii","xmlcharrefreplace").decode()}</a></h3></div></li>')
    return '<ol class="entries type" data-legacy="titles of older posts, not checked by check_claims">' + "".join(rows) + "</ol>"

# ---------- blog posts ----------
POST_FIXES = [
    ('<span class="badge blue">19 Years Old</span>', ''),
    ('Code4Compassion Winner</span>', 'Built at Code4Compassion</span>'),
    ('<div class="metric-label">Code4Compassion Winner</div>', '<div class="metric-label">Built at Code4Compassion</div>'),
    ('Won Code4Compassion Mumbai. But more importantly:', 'Built at Code4Compassion Mumbai. But more importantly:'),
    ('Won Code4Compassion. Now rebranded', 'Built at Code4Compassion. Now rebranded'),
    ('Code4Compassion hackathon wins', 'Code4Compassion hackathon builds'),
    ('Mumbai \u2014 Winner (Open Permit)', 'Mumbai (Open Permit)'),
    ('Built AFOG (now Open Permit) in 10 hours. Won hackathon. Became', 'Built AFOG (now Open Permit) in 10 hours. It became'),
    ("<p>500 users wasn't luck \u2014 it was the right abstraction", "<p>The early interest was not luck \u2014 it was the right abstraction"),
    ('<h4>Adventurers Guild 1000 Users</h4>', '<h4>Adventurers Guild growth</h4>'),
    ('<p>From 500 to 1000 active users. Growth is primarily referral-driven right now; scaling to 1000 requires a more systematic acquisition channel',
     '<p>Growth is referral-driven right now. Scaling needs a more systematic acquisition channel'),
    ('<strong>88</strong><span>Merged PRs in other repos</span>', '<strong>72</strong><span>Merged PRs in 27 repos I do not own, as of 21 Dec 2026</span>'),
    ('<strong>36</strong><span>Merged PRs in scikit-bio</span>', '<strong>37</strong><span>Merged PRs in scikit-bio, as of 21 Dec 2026</span>'),
    ('Accepted for Google Summer of Code 2026 under NumFOCUS/scikit-bio. The work focuses on', 'Completed Google Summer of Code 2026 under NumFOCUS/scikit-bio. The work focused on'),
    ('<span class="badge amber">PR #2470 in review</span>', '<span class="badge green">PR #2470 merged 31 May 2026</span>'),
    ('<strong>1</strong><span>PR in review</span>', '<strong>1</strong><span>PR, merged 31 May 2026</span>'),
]

def to_ascii(t):
    def in_script(m):
        return m.group(0).encode("ascii", "backslashreplace").decode().replace("\\x", "\\u00")
    parts = re.split(r"(<script.*?</script>)", t, flags=re.S)
    for k, p in enumerate(parts):
        if p.startswith("<script"):
            parts[k] = in_script(re.match(r".*", p, re.S))
        else:
            parts[k] = p.encode("ascii", "xmlcharrefreplace").decode()
    return "".join(parts)

def rewrap_post(path):
    t = path.read_text()
    slug = path.stem
    fresh = "<!--meta-->" not in t
    # description from the old tags, else the hero lead
    m = re.search(r'<meta name="description" content="([^"]*)"', t)
    lead = re.search(r'class="post-hero-lead">(.*?)</p>', t, re.S)
    t_title = re.search(r"<title>(.*?)</title>", t, re.S)
    if fresh:
        desc = html.unescape(m.group(1)) if m else html.unescape(re.sub(r"<[^>]+>", "", lead.group(1))) if lead else "Abid Khan"
        title = html.unescape(t_title.group(1)).strip()
        for fx in POST_FIXES:
            pass
        for a, b in POST_FIXES:
            t = t.replace(a, b)
        desc = desc.replace("Code4Compassion hackathon wins", "Code4Compassion hackathon builds")
        t = re.sub(r"<head>.*?</head>", lambda _: "<head>\n" + HEAD_STATIC + "\n" + head_meta(title, desc, f"/blog/{slug}.html") + "\n</head>", t, flags=re.S)
        t = re.sub(r"<body[^>]*>", '<body class="notebook">', t, count=1)
        t = re.sub(r"<header>.*?</header>", lambda _: rail("/log/"), t, count=1, flags=re.S)
        t = re.sub(r'<footer class="site-footer">.*?</footer>', lambda _: foot(), t, count=1, flags=re.S)
        t = re.sub(r'<main>', '<main id="main">', t, count=1)
        t = re.sub(r'\s*<span class="card-icon">.*?</span>', "", t, flags=re.S)
        t = re.sub(r'\s*<a href="lews-blog/index.html"[^>]*>.*?</a>', "", t, flags=re.S)
        t = t.replace('href="../index.html"', 'href="/"').replace('href="index.html"', 'href="/log/"')
        t = re.sub(r'href="(?!https?:|/|#|mailto:)([a-z0-9-]+\.html)', r'href="/blog/\1', t)
        t = t.replace('href="../asia-movement-map', 'href="/asia-movement-map')
    else:
        t = re.sub(r"<!--rail-->.*?<!--/rail-->", lambda _: rail("/log/"), t, flags=re.S)
        t = re.sub(r"<!--foot-->.*?<!--/foot-->", lambda _: foot(), t, flags=re.S)
    path.write_text(to_ascii(t))

def write_sitemap():
    urls = ["/", "/research.html", "/gpu.html", "/open-source.html", "/animals.html", "/builds.html",
            "/community.html", "/garage.html", "/log/", "/asia-movement-map/"]
    urls += [f"/blog/{slug}.html" for slug, _, _ in POSTS]
    body = "".join(f"  <url><loc>{SITE}{u}</loc></url>\n" for u in urls)
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /card.html\nDisallow: /qr.html\n\nSitemap: {SITE}/sitemap.xml\n")

def main():
    pages = build_pages()
    write_sitemap()
    if "--posts" in sys.argv:
        for p in sorted((ROOT / "blog").glob("*.html")):
            if p.name == "index.html":
                continue
            rewrap_post(p)
    print("built", len(pages), "pages:", ", ".join(pages))

if __name__ == "__main__":
    main()
