# Quickstart: a family site in five days

For someone who wants a password-protected family site with a tree, a map of places and six to eight life stories by a fixed date (say Christmas Eve), with Claude Code doing most of the work. Everything named here is in this repo. Rules that always apply: [../rodopis/rules.md](../rodopis/rules.md).

## Before day 1 (one hour)

1. Clone the repo, open it in Claude Code. The agents in `.claude/agents/` load by themselves. Switch on the hooks ([../rodopis/setup.md](../rodopis/setup.md)): copy `.claude/settings.example.json` to `.claude/settings.json`.
2. Fill in [../rodopis.config.md](../rodopis.config.md): your tree backend (MyHeritage or a local GEDCOM), language, who the owner of the tree is.
3. Create your private data folders `genealogy/` and `genealogy/web/` (ignored by git). Put your GEDCOM export there if you have one. Never commit it.
4. Collect what the family has: photos (scan at 600 dpi), documents, letters, signatures. One folder per person.
5. ChatGPT with a paid plan, signed in by you in Chrome, a project "Family tree" ([../rodopis/chatgpt-in-chrome.md](../rodopis/chatgpt-in-chrome.md)). A free Netlify account.

## Day 1: the tree and the plan

- Build the tree block: `python -I web/builder/gedcom_tree.py genealogy/tree.ged @I1@ --generations 4 --out genealogy/web/tree.json`, check it by hand (deaths the file misses: `"deceased": true`; anyone who may be alive: remove), paste it into `genealogy/web/site.json` as `"tree"` and rename the two sides. Ancestors whose dates are only a range or "after ..." are left out until you add `"deceased": true` yourself. Without a GEDCOM, write the block by hand from your tree (format in [../web/builder/SCHEMA.md](../web/builder/SCHEMA.md)).
- Pick the 6 to 8 people. Best: those with photos and some documents, spread over both sides. Cut the list rather than make thin pages.
- Ask `genealogy-agent` for a status file per person (`genealogy/people/<slug>/status.md`, template in [../rodopis/templates/person-status.md](../rodopis/templates/person-status.md)): what is known, with sources.
- Build the example once to see the look: `python web/builder/build.py web/builder/example out/` and open `out/index.html`.

## Day 2: facts for the pages

- `genealogy-agent` sends specialists only where a page needs it (`rod-matriky` for registers, `rod-mista` for houses and addresses, `rod-tisk` for newspapers, `rod-vojna` for soldiers). Limit: one pass per person, no deep research now.
- For each person write down: 5 to 7 chapters (years, place, what happened), the documents that prove each chapter (crops), the places with coordinates, the signature if they wrote one.
- `rod-auditor` checks each status file against the minimum of a page.

## Day 3: images

- Real material first: crop the documents and signatures, colour the best photos faithfully ([../rodopis/image-prompt-examples.md](../rodopis/image-prompt-examples.md), example 4), postcards of the places ([../rodopis/sources-postcards-museums-trades.md](../rodopis/sources-postcards-museums-trades.md)).
- Paintings: one header painting with the likeness per person (example 1), a few backgrounds (example 2), one object sheet per person (example 3).
- Plan for the image limit: ChatGPT stops after a few dozen images and resets after hours. Do the header paintings first, everything else only if time allows.
- Badges: real photo where one exists ([../rodopis/portraits.md](../rodopis/portraits.md)); everyone else gets the generic silhouette (`"src": "silhouette:man"`, `woman`, `child`, `girl`, `baby`).

## Day 4: pages and the gate

- `rod-web` writes `genealogy/web/people/<slug>.json` per person from the status files and research, nothing invented, and builds: `python web/builder/build.py genealogy/web genealogy/web/out`.
- Places page and album: add `places_map` (one old map sheet of your region, [../rodopis/sources-postcards-museums-trades.md](../rodopis/sources-postcards-museums-trades.md)) and `album` (the real family photos, whole) to `site.json`.
- Gate: `python web/builder/gate.py genealogy/web/out`, then a fresh run of `rod-web` checks each page side by side with your best page at 1366 and 390 px ([../web/quality-gate.md](../web/quality-gate.md)). Only then `"gate": "passed"`.

## Day 5: online with a password

- Netlify, once: a new site from a folder, the two environment variables `SITE_USER` and `SITE_PASSWORD`, the edge function and `netlify.toml` from [../web/hosting/](../web/hosting/) ([../web/deploy.md](../web/deploy.md), "Password on Netlify").
- Never upload `out/` as it is: it holds the gate's working files and previews. `web/builder/deploy_surgical.py` copies only the pages that passed the gate into a deploy folder (first deploy: [../web/deploy.md](../web/deploy.md), "The very first deploy"); add the `web/hosting/static/` files, deploy, then check without the password: `curl -s -o /dev/null -w "%{http_code}" https://YOUR-SITE/` must print `401`.
- Send the address and the password to the family separately (the password not in the same message as the link).

## What to leave out when time is short

Keep: the tree, the places page, the header painting and chapters with document crops, the family section. Leave for later: scrollytelling episodes, series of images, "what they wore", reconstructions in several poses, the album by decade. A page with fewer images is fine; a page with invented facts or a changed face is not.
