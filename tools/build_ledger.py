#!/usr/bin/env python3
"""Write data/ledger.json: the last 10 merged PRs by LarytheLord in repos he does not own.

Run by hand before a deploy. Needs the gh CLI, signed in. The page only reads the
static JSON file; no token and no API call ever reach the browser.

  python3 tools/build_ledger.py          # writes data/ledger.json
  python3 tools/build_ledger.py --count  # prints the filtered merged-PR count
"""
import json, subprocess, sys, datetime, pathlib, collections

AUTHOR = "LarytheLord"
# own account, employer org, client org
EXCLUDE_OWNERS = ["LarytheLord", "Open-Paws", "rebl-network"]
# hackathon team repos (owners other than the three above)
EXCLUDE_TEAM = {"DotSlash-9-0", "Yash-01907", "sujallchaudhary", "Super1115"}

def fetch():
    cmd = ["gh", "search", "prs", "--author", AUTHOR, "--merged", "--limit", "1000",
           "--json", "repository,title,number,url,closedAt", "--"]
    cmd += ["-user:" + o for o in EXCLUDE_OWNERS]
    out = subprocess.run(cmd, check=True, capture_output=True, text=True).stdout
    prs = json.loads(out)
    keep = []
    for p in prs:
        owner = p["repository"]["nameWithOwner"].split("/")[0]
        if owner in EXCLUDE_TEAM:
            continue
        keep.append(p)
    return keep

def main():
    prs = fetch()
    if "--count" in sys.argv:
        repos = collections.Counter(p["repository"]["nameWithOwner"] for p in prs)
        print(f"{len(prs)} merged PRs in {len(repos)} repos; scikit-bio: {repos['scikit-bio/scikit-bio']}")
        return
    prs.sort(key=lambda p: p["closedAt"], reverse=True)
    items = [{
        "repo": p["repository"]["nameWithOwner"],
        "number": p["number"],
        "title": p["title"],
        "url": p["url"],
        "merged": p["closedAt"][:10],
    } for p in prs[:10]]
    doc = {"generated": datetime.date.today().isoformat(),
           "query": "gh search prs --author LarytheLord --merged, excluding own, Open-Paws, rebl-network and hackathon team repos",
           "items": items}
    path = pathlib.Path(__file__).resolve().parent.parent / "data" / "ledger.json"
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=True) + "\n")
    print("wrote", path, len(items), "items")

main()
