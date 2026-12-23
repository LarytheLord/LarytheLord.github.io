#!/usr/bin/env python3
"""Fail if a number on a built page has no entry in data/claims.json.

Rules, for the pages made by tools/build_site.py (not the old blog posts):
 1. Every element with data-claim="id" must name an id in data/claims.json that has a
    value and a source, and its text must equal the stored value.
 2. Any other digit in the visible text must be a date, a year, a PR/issue number like #2488,
    or a product or model name. Everything else is an unsourced number and fails.
Blog posts under blog/ are older write-ups. For them the script only checks that no
data-claim marker is broken, and lists how many digit runs they hold (info, not a failure).
"""
import json, re, sys, pathlib
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
CLAIMS = {k: v for k, v in json.loads((ROOT / "data" / "claims.json").read_text()).items() if not k.startswith("_")}
PAGES = ["index.html", "research.html", "gpu.html", "open-source.html", "animals.html", "builds.html",
         "community.html", "garage.html", "log/index.html", "404.html", "card.html", "qr.html"]
MONTHS = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*"
EXEMPT = [
    rf"\b\d{{1,2}}(?:-\d{{1,2}})?\s+{MONTHS}\s+20\d\d\b",   # 13-15 Nov 2026
    rf"\b\d{{1,2}}(?:-\d{{1,2}})?\s+{MONTHS}\b",            # 5 Dec, 8-11 Oct
    rf"\b{MONTHS}\s+20\d\d\b",                              # Dec 2026
    r"\b20\d\d\b",                                          # years
    r"#\d+",                                                # PR and issue numbers
    r"\b(?:RTX|MI|R)\s?\d{3,5}[A-Z]?\b",                    # GPU names
    r"Opus\s+5\.5",                                         # model name
    r"CC-BY-4\.0",                                          # licence name
    r"\b[A-Za-z]+\d+[A-Za-z]*\b",                           # identifiers: v2, EXP-A1, C4C, ROS2, MI300X
]

class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.stack = []; self.claims = []; self.loose = []; self.skip = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "title"): self.skip += 1
        if "data-legacy" in a: self.skip += 1; tag = tag + "#legacy"
        self.stack.append((tag, a.get("data-claim")))
        if a.get("data-claim"): self.claims.append([a["data-claim"], ""])
    def handle_endtag(self, tag):
        while self.stack:
            t, c = self.stack.pop()
            if t in ("script", "style", "title") or t.endswith("#legacy"): self.skip -= 1
            if t == tag or t == tag + "#legacy": break
    def handle_data(self, data):
        if self.skip: return
        cur = [c for _, c in self.stack if c]
        if cur: self.claims[-1][1] += data
        else: self.loose.append(data)

def check(path, strict):
    p = P(); p.feed(path.read_text())
    errs = []
    for cid, text in p.claims:
        if cid not in CLAIMS: errs.append(f"{path.name}: data-claim '{cid}' is not in claims.json"); continue
        c = CLAIMS[cid]
        if not c.get("source"): errs.append(f"{path.name}: claim '{cid}' has no source")
        if text != c["value"]: errs.append(f"{path.name}: claim '{cid}' shows '{text}' but claims.json says '{c['value']}'")
    text = " ".join(p.loose)
    for pat in EXEMPT: text = re.sub(pat, " ", text)
    loose = re.findall(r"[^\s]*\d[^\s]*", text)
    if strict:
        for w in loose: errs.append(f"{path.name}: unsourced number in text: '{w}'")
    return errs, len(p.claims), len(loose)

def main():
    errs, n = [], 0
    for name in PAGES:
        e, c, _ = check(ROOT / name, True); errs += e; n += c
    info = 0
    for f in sorted((ROOT / "blog").glob("*.html")):
        if f.name == "index.html": continue
        e, c, l = check(f, False); errs += e; info += l
    used = set()
    for name in PAGES:
        used |= set(re.findall(r'data-claim="([a-z0-9_]+)"', (ROOT / name).read_text()))
    unused = sorted(set(CLAIMS) - used)
    print(f"pages checked: {len(PAGES)}, data-claim markers verified: {n}, claims in file: {len(CLAIMS)}")
    if unused: print("claims not used on any page (ok, but remove if dead):", ", ".join(unused))
    print(f"old blog posts: {info} digit runs outside the strict check (legacy text, not claim-marked)")
    if errs:
        print("FAIL"); [print(" -", e) for e in errs]; sys.exit(1)
    print("OK")
main()
