#!/bin/sh
# Check every link in the built pages.
#   internal links: the target file must exist in the repo
#   external links: curl must get a 2xx or 3xx (a few sites refuse bots, those are listed as "blocked")
# Usage: sh tools/check_links.sh [--internal]
cd "$(dirname "$0")/.." || exit 1
FILES=$(find . -name '*.html' -not -path './tools/*' -not -path './asia-movement-map/*' -not -path './.git/*')
LINKS=$(for f in $FILES; do grep -oE '(href|src)="[^"]+"' "$f" | sed -E 's/^(href|src)="//;s/"$//' | sed "s|^|$f |"; done)
bad=0
echo "$LINKS" | grep -E ' (/|\.\.?/|[a-z0-9-]+\.html)' | grep -vE ' (https?:|mailto:|data:|#)' | while read -r f l; do
  p=${l%%#*}; p=${p%%\?*}; [ -z "$p" ] && continue
  case "$p" in /*) t=".$p";; *) t="$(dirname "$f")/$p";; esac
  [ -d "$t" ] && t="$t/index.html"
  [ -f "$t" ] || echo "MISSING internal: $f -> $l"
done > /tmp/links_internal.txt
cat /tmp/links_internal.txt
echo "internal: $(echo "$LINKS" | grep -vE ' (https?:|mailto:|data:|#)' | awk '{print $2}' | sort -u | wc -l | tr -d ' ') unique targets, $(wc -l < /tmp/links_internal.txt | tr -d ' ') missing"
[ "$1" = "--internal" ] && exit 0
echo "$LINKS" | awk '{print $2}' | grep -E '^https?:' | grep -vE '^https://abikhn\.me' | sed 's/&amp;/\&/g' | sort -u > /tmp/links_ext.txt
n=0; fail=0
while read -r u; do
  n=$((n+1))
  c=$(curl -s -o /dev/null -w '%{http_code}' -L --max-time 15 -A 'Mozilla/5.0 (Macintosh) link-check' -I "$u")
  case "$c" in 2*|3*) ;; *) c=$(curl -s -o /dev/null -w '%{http_code}' -L --max-time 20 -A 'Mozilla/5.0 (Macintosh) link-check' "$u");; esac
  case "$c" in
    2*|3*) ;;
    999|403|429) echo "blocked ($c): $u";;
    *) echo "FAIL ($c): $u"; fail=$((fail+1));;
  esac
done < /tmp/links_ext.txt
echo "external: $n unique links, $fail failed"
[ "$fail" -eq 0 ]
