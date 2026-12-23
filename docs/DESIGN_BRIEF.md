# abikhn.me rebuild: design brief and task list (21 Dec 2026)

Direction picked by Abid: builder's workshop. Not old, not common, not AI-looking.

## 1. What the Pinterest home feed says about his taste

Read from his own feed (about 45 pins, 21 Dec), not from a search:

- Warm material spaces: raw wood tables, concrete walls, stone rooms, plants, big windows, an industrial kitchen with open steel shelving. Lived-in, not showroom.
- Work surfaces with stuff on them: a laptop on a desk buried in papers and notebooks, an office full of clutter, whiteboards with a person pointing.
- Handwritten notebooks: ruled pages, spiral binding, planning notes in pen ("Goal / 90-day goal / channels / key people").
- Technical gear with honest labels: Arc'teryx pack, outdoor brand charts, hang tags, product spec cards.
- Street and film photography: a rider in a helmet outside a coffee shop, a man running in the rain, airport walks.
- One loud painting: thick impasto oil, a figure on fire walking through a grey crowd. The only strong colour in a calm feed.
- Discipline lines on walls and old phones ("act like the person you want to become", a Nokia text). Words as objects in a scene, not as banners.

Translation: calm, tactile, materials you can touch, one burning accent, real work visible on the surface, words that look written or printed on things.

## 2. Concept: "The Bench"

The site is his workbench, seen from above. Things on it are real work in progress, each with a tag that says what it is, its status, and where the proof lives. No hero speech. You walk up to a bench and see what is being built.

Three layers:
1. The bench (home): what is on it right now, with status tags.
2. The drawers (sections): research, GPU/HPC, open source, animals, builds, community.
3. The log (blog plus a live work ledger): dated entries, newest first, like a lab notebook.

## 2b. The loft (from his interior pins, 12 studied closely)

The interiors he saves are almost all the same building type: a double-height industrial loft. What repeats:
- Double height with a mezzanine: a thin upper floor with a steel rail looking down on the main room.
- Many shot from above: overhead or from the mezzanine, so you see the whole floor plan at once.
- Steel-frame (Crittall) windows: thin dark grids of glass panes; one pin has a garage with motorbikes behind a glass wall.
- Raw shell, warm fill: board-formed concrete, exposed brick or beams, then warm wood (slatted ceilings, long timber desks, open shelving), plants everywhere.
- Open shelving full of real objects: books, jars, tools, records. Nothing hidden in cabinets.
- Work happens in the living space: DJ decks on a timber table, a desk under the window, laptops among plants.
- One loud object per room: an orange sofa, a red rug, a smiley rug, a disco ball. The rest is neutral.
- Hard daylight: sun shadows of the window grid falling across the floor.
- Lived-in mess: unmade bed, clothes rail, cables. Real, not staged.

How each becomes the site:
- Mezzanine = a slim fixed top rail (name, 5 links, and the live ledger ticker). The main floor sits below it at full height.
- Overhead view = the home page is a floor plan: zones laid out on one screen (research desk, GPU bench, animal work, builds, shelf of writing), each zone labelled like an architect's drawing (mono labels, thin leader lines). Click a zone to walk into it.
- Steel window grid = the page grid itself. Sections sit in panes divided by 1px dark steel lines (#1E1F1C), not in floating cards. Wide screens show 3 to 4 panes per row; phones stack them like looking through one pane at a time.
- Open shelving = lists of work are shelves: horizontal rows, each item an object with a hang tag, varied widths (a paper is thin, a project is wide). No identical cards.
- Garage behind glass = a "Garage" page for side builds, hackathons, the quant bot, the vlog and the bike: visible through a glass-pane frame, slightly darker.
- Daylight = the home floor gets a faint window-grid shadow that moves with the visitor's local time (morning from the left, evening long and warm from the right, off at night). CSS only, under 1 KB, disabled with reduced motion. This is the one signature detail.
- One loud object = the fire accent appears once per screen, as the "live now" object.
- Lived-in = the bench shows real in-progress mess: last commit message, a failing experiment marked as failing, a note in his handwriting.

Palette update: add plant green #4E6B3F (small, for "live" status dots and the plant accents) and brick #9A4A32 (rules on the Garage page). Concrete becomes the main background in dark mode (#2A2A27 with a soft board-formed texture); paper #F2EEE6 stays the light mode.

## 3. Visual system

Colour (4 plus 1, nothing else):
- Paper: warm off-white #F2EEE6 (notebook page, not pure white)
- Concrete: #2B2B29 for text, #8A877F for secondary
- Wood: #6B4F3A, used sparingly for rules and tags
- Ruled-line blue: #9DB4C8 at low opacity, only for notebook rules
- Fire: #E8590C, the single accent; used for "live/now" marks, the cursor, and hover. Max one fire element per screen.

Type (avoid the overused set: no Inter-only page, no Space Grotesk, no Poppins, no Playfair):
- Body and headings: "Familjen Grotesk" or "Schibsted Grotesk" (plain, slightly mechanical, free)
- Labels, tags, numbers, the ledger: "Commit Mono" or "Martian Mono" (spec-sheet feel)
- Margin notes: his own handwriting scanned as SVG (3 to 6 short notes), never a script webfont

Texture and form:
- Paper grain at 3 to 4 percent, flat, no gloss.
- Hang-tag cards: rectangle with a punched hole and a string line, mono text: NAME / STATUS / SINCE / PROOF. Status words only from the truth list: live, done, in progress, rejected, paused.
- Ruled-notebook columns with a left margin line for the log pages.
- Square corners or 2px max. Hairline 1px rules. No shadows except one hard offset on tags (2px, concrete colour).
- Photos: his own, grain kept, no rounded corners, small captions in mono with date and place.

Motion (small, physical):
- Tags swing 2 degrees on hover, once.
- Ledger lines type in only on first load of /log, not on home.
- Respect prefers-reduced-motion. No scroll-jacking.

## 4. Anti-slop rules (reject any build that breaks one)

- No gradient blobs, glassmorphism, aurora backgrounds, purple-to-blue anything, neon glow.
- No centered hero with "Hi, I'm Abid, a passionate developer". No typewriter role cycler.
- No skill bars, percent rings, logo walls of tech icons, emoji icon grids.
- No identical 3-column project cards with the same shadow and "View project" button.
- No particles, no 3D tilt cards, no cursor trails, no background video (drop the 11 MB 4K mp4).
- No stock illustrations or AI-generated images. Every image is his own photo, scan or screenshot.
- No unsourced number. Every number on the site has a source line in data/claims.json.
- Pure ASCII in copy; first person; short sentences in his voice.

## 5. Information architecture

Home (the bench):
- Top line, mono: "Abid Khan. Builds evals, GPU kernels and tools for animals. Gujarat, India."
- "On the bench now" (3 to 5 tags): values-laundering v2 rebuild (in progress), scikit-bio GPU work after GSoC (in progress), Open Permit (working MVP), Mitacs Dalhousie May to Jul 2027 (accepted).
- A one-paragraph note in his words: what he is trying to figure out (judges, records, animals).
- Live ledger strip: last 8 merged PRs or commits, pulled from GitHub at build time.

Drawers:
1. Research: Softer Words or Missing Facts (Apart sprint, done); values laundering (all three submissions rejected, said plainly, v2 in progress); SpeciesismBench (registry PR closed unmerged, said plainly). Honest status is the design feature, not hidden.
2. GPU and HPC: GSoC 2026 scikit-bio (completed), PERMANOVA/Mantel GPU backends, permdisp kernel, pcoa #2671, ROCm CI #2682, NVIDIA and AMD testing. No speedup number until verified.
3. Open source: "about 70 merged PRs across about 27 repos, half in scikit-bio (count as of 26 Nov 2026)", with a link to the live GitHub search. Named repos only where merged.
4. Animals: Open Paws (Aug 2025 to now), Open Permit, Tiger ID (tied first, 25 Oct 2026), no-animal-violence ESLint and VS Code tools, Asia Movement Map (public edition), AVA Summit Bangkok (supported).
5. Builds: Adventurers Guild (live, early, honest numbers or none), Knight Medicare (technical co-founder, waitlist), rls-open-check, regwatch, QuestGuard, Civilization in Space (NASA Space Apps 2025 regional finalist).
6. Community: Gemini Campus Ambassador 2025 (workshops), AWS Student Builder Campus Leader 2026 (role only, no target numbers), IIMA Ventures AI Summer Residency 2026 (CV wording "Selected").

Log: existing blog posts restyled as notebook pages, dated; GSoC milestone posts first.

Footer: CV (current truthful one), GitHub, LinkedIn, X, email by contact form or obfuscated.

## 6. Open claims Abid must confirm before they go live

1. PERMANOVA speedup (8x on CV vs 1.8x / 2.4x elsewhere): check the benchmark log and merged PR text.
2. OpenHands PR: merged or not.
3. Gemini workshop numbers (73 participants, 12 submissions).
4. Merged-PR count: recount with filters (exclude hackathon orgs) and date it.
5. IIMA wording.
6. Which client work may be named at all (REBL, MII).

## 7. Tasks

Phase 0, safety (before any redesign; audit 21 Dec in scratchpad site_audit.md):
- [ ] URGENT: live Abid-Khan-CV.pdf is the November CV (84 PRs/32 repos, 1.8x, "overturned twice"). Replace with the 5 Dec CV after its own claims are rechecked.
- [ ] Rebase refresh/content-2026-12 on origin/main (one conflict: blog/gsoc-scikit-bio-numba.html); it already drops 500+, 99 repos, 19-year-old, dead PR links, the mp4, and adds OG on home and card/qr pages.
- [ ] Still open on the branch: unsourced NASA, IIMA "43 of 32,000+", "39 contributors", "Code4Compassion Winner", XERJ claims; sample-blog; OG on blog posts; PR #2503 shown in review (merged).
- [ ] PR count: live gh count 21 Dec is 89 merged in 32 repos (37 scikit-bio), excluding own, Open-Paws, rebl-network, but including hackathon orgs. CV says 69/27. Pick one filtered, dated count and use it everywhere (site and CV).
- [ ] adventurersguild.space did not answer curl; check in a browser.
- [ ] Two deployers (legacy branch build + pages.yml): keep one.
- [ ] Contact email: site uses the openpaws address, CV uses Gmail; pick one.

Phase 1, content:
- [ ] data/work.json: one entry per item above, each with status, dates, links, source.
- [ ] data/claims.json: every number with its source; build fails if a page number has no entry.
- [ ] Abid writes the home note and 3 to 6 margin notes by hand (scan to SVG).

Phase 2, design:
- [ ] One static mock of home and one drawer page; Abid approves or kills it before any more pages.
- [ ] Build tokens (colours, type, spacing) in one CSS file; no framework needed (plain HTML/CSS on GitHub Pages, small JS for the ledger).

Phase 3, build:
- [ ] Home, 6 drawers, log index, restyled posts.
- [ ] GitHub ledger generated at build time by a script (no API call from visitors' browsers; no token in the page).
- [ ] OG tags and one OG image per page; sitemap; 404 page in the same style.

Phase 4, check:
- [ ] Every link returns 200 (script), Lighthouse 90+ on mobile, total home weight under 500 KB.
- [ ] ASCII sweep and claim check against data/claims.json.
- [ ] Abid reads every page on his phone. Push only on his go, via a PR.
