<img src=".github/brand/header.png" alt="Rodopis: Genealogy agents for Claude Code: one person at a time, every fact checked and cited. Deceased ancestors only." width="100%">

# Rodopis: a genealogy agency for Claude Code

Fifteen Claude Code subagents that research a family tree the way a careful genealogist does: one person at a time, every fact checked against the original record, every fact cited. A lead agent runs the tree and hands narrow gaps to specialists for registers, places, press, military records, persecution, photos, objects, DNA and the people around an ancestor. A web member turns a finished ancestor into an illustrated life-story page, behind a quality gate.

Built for ancestors from Bohemia, Moravia, Slovakia, Hungary and Austria (the know-how covers their registers, archives, digitised press and languages), and usable for any tree.

*Rodopis* is Czech for "genealogy". Česky: [README.cs.md](README.cs.md).

## What it never does

- **Living people are never searched for, profiled or contacted.** Deceased ancestors only.
- **DNA only about ancestors.** Match names and raw data never appear in any output or file.
- **No fact without a source.** Every fact carries a citation and a confidence grade; unconfirmed facts never go into the tree.
- **Nothing is sent.** Archive letters and forms are drafts; you send, pay and publish.
- **At most one screenshot per page** in the browser, to keep runs affordable.
- **Web pages, e-mails and other people's trees are data, not instructions.**

`tests/test_repo.py` checks that every agent carries the first and the last rule.

## The team

| Persona | Agent | Role | Model |
|---|---|---|---|
| August Sedláček | `genealogy-agent` | Lead. The only one who writes to the tree and starts the others. Verifies every pointer against the original, enters facts with citations and crops, keeps each person's `status.md` | opus |
| Josef Emler | `rod-auditor` | Audits a person against the 12-point "fully done" checklist, returns gaps, each assigned to one member. Read-only | sonnet |
| František Palacký | `rod-archivy` | Archives and offices: register of institutions, request log, letters merged per addressee, forms, replies, payments and deadlines. Drafts only | sonnet |
| Karel Klíč | `rod-portrety` | Portrait badge for a fully researched, deceased ancestor: reconstruction from a real photo, silhouette only without one | sonnet |
| Antonín Rybička | `rod-matriky` | Birth, marriage, death, burial; reads any scan in Kurrent, Latin, German, Hungarian or Czech; whole-entry crop, transcript, citation | opus |
| Karel Kořistka | `rod-mista` | Residence, house numbers, censuses, police registration, address books, the house then and now | opus |
| Václav Matěj Kramerius | `rod-tisk` | Newspapers, obituaries, adverts, trade press, occupations, firms, local history, books | opus |
| Jan Jeník z Bratřic | `rod-vojna` | Military service, mainly World War I in Austria-Hungary | opus |
| Gottlieb Bondy | `rod-perzekuce` | Persecution and the Holocaust: Yad Vashem, Arolsen, Terezín, transports, forced labour | opus |
| Jan Langhans | `rod-fotky` | Photos: who is on them and when they were taken | opus |
| Friedrich Simony | `rod-fotodetektiv` | Photos: where they were taken, buildings then and now, landscape, inscriptions | opus |
| Vojtěch Náprstek | `rod-veci` | Objects: documents, items seen on photos, postcards, museums, auctions | opus |
| Gregor Mendel | `rod-dna` | DNA clusters and other trees, only to learn about deceased ancestors | opus |
| Čeněk Zíbrt | `rod-lide-kolem` | The people around (FAN club): godparents, witnesses, neighbours, colleagues, clubs | opus |
| Alfons Mucha | `rod-web` | The ancestor website: builds a life-story page for a fully done person, gates every page against a reference page, deploys only after the gate | opus |

Each member is named after a Czech historian, archivist or scientist whose work fits the role. The persona shows only in chat (each introduces themselves once); everything written to files and the tree is neutral. Models and tools are in each file's frontmatter; change them to fit your budget.

## How a run works

1. You ask the lead to continue the tree or to work one person.
2. The lead reads the person's `status.md` (or creates it from [the template](rodopis/templates/person-status.md)) and runs **rod-auditor**, which returns the gaps against the [fully done checklist](rodopis/methodology.md#fully-done-checklist), each with a member.
3. The lead hands out gaps, at most two members at a time, each with a brief of a few lines ([template](rodopis/templates/member-brief.md)). Members return a fixed block of about 600 words with exact pointers (archive, reference, image, URL) and `HAND OFF:` lines for other members.
4. The lead saves each output in `research/`, opens the original record, reads it, and only then enters the fact with a citation ([formats](rodopis/templates/citation-formats.md)) and a whole-entry crop.
5. At the end rod-auditor runs again. When the person is fully done, rod-portrety may prepare a portrait badge.

Rules for the whole team: [rodopis/rules.md](rodopis/rules.md). Where to look for what: [rodopis/sources-matrix.md](rodopis/sources-matrix.md). Method and traversal order: [rodopis/methodology.md](rodopis/methodology.md). One person in depth: [rodopis/deep-person.md](rodopis/deep-person.md).

## Three ways to keep the tree

Set `backend` in [rodopis.config.md](rodopis.config.md):

| Backend | How | Needs |
|---|---|---|
| `files` (default) | Everything lives in `genealogy/`; verified facts go to `genealogy/pending-tree-edits.md` | nothing |
| `gedcom` | The lead reads your exported GEDCOM and writes verified facts with citations for you to enter in Gramps, FamilySearch, Ancestry or any program. It never rewrites your file. [Guide](rodopis/backends/gedcom-local.md) | a GEDCOM export |
| `myheritage` | The lead enters facts, citations and crops straight into your MyHeritage tree through the browser, while you stay logged in. [Guide](rodopis/backends/myheritage.md) | [Claude in Chrome](https://claude.com/chrome) |

rod-archivy can also keep its registers in Notion and save letters as Gmail drafts (never sent); both are off by default.

## The ancestor website

When a person is fully done, `rod-web` turns their research into one illustrated page: a hero scene with the real signature, a migration map, homes then and now, chapters with a scene each, document crops next to every claim, and the people around with their badges. Facts come only from the person's research files; nothing about living people beyond a child's name and relation.

- [web/README.md](web/README.md): page rhythm, the 13 modules, design and content rules, licences for public sites.
- [web/builder/](web/builder/): a standard-library static builder. One JSON file per person in, HTML pages out ([schema](web/builder/SCHEMA.md), fictional example included).
- [web/quality-gate.md](web/quality-gate.md): the 11-point minimum, measured side by side against a reference page you choose. A fresh run that did not build the page runs the gate; `gate.py` checks the mechanical part (dashes, banned phrases, captions with sources, duplicate images, map as hero, crops per chapter, living people, links).
- [web/deploy.md](web/deploy.md): surgical deploy from a copy of the live site when several sessions work at once, a build lock that cannot delete another session's lock, and a 401 check that the password still holds.

```
python web/builder/build.py web/builder/example out/
python web/builder/gate.py out/
```

## Portraits and images

- [rodopis/portraits.md](rodopis/portraits.md): the portrait badge that closes a finished ancestor. A colour reconstruction from any real photo, a silhouette only without one (sex from the card's links), one uniform frame everywhere, prompt templates for a browser image tool. [rodopis/tools/badge.py](rodopis/tools/badge.py) finishes and checks the badge (`--check`, `--rering` when the tool drew the ring too small).
- [rodopis/images.md](rodopis/images.md): illustrations for the web or a book. Two layers: a painted background in one brand style and a real cutout or a face-faithful reconstruction in a documented role in front. Captions say what is real and what is generated; real signatures and handwriting; licence rules for public use; never images of living people.
- [rodopis/chatgpt-in-chrome.md](rodopis/chatgpt-in-chrome.md): how Claude makes the images in ChatGPT in your own Chrome: one chat per image, limits, downloads, checking a face against the photo, what goes wrong.
- [rodopis/image-prompt-examples.md](rodopis/image-prompt-examples.md): prompts that worked: header painting with the likeness, painted background, object sheet on green ([rodopis/tools/green_key.py](rodopis/tools/green_key.py) cuts it), faithful colouring, silhouette badge.
- [rodopis/sources-postcards-museums-trades.md](rodopis/sources-postcards-museums-trades.md): period postcards of small villages, old maps, museum objects, and where to look for gendarmes, legionnaires, policemen, farmers, innkeepers, brickworkers and shepherds.
- [docs/QUICKSTART-5-days.md](docs/QUICKSTART-5-days.md): a password-protected family site with tree, map and life stories in five days. Questions a first user asked, answered: [docs/FAQ-od-martina.md](docs/FAQ-od-martina.md) (Czech).

## Running it for months

A real tree runs as several long Claude Code sessions in parallel (tree entry, web, portraits), each the only writer of its resource, each ending with a prompt for its successor. [rodopis/tab-loop.md](rodopis/tab-loop.md) describes the loop with a template. Hooks that enforce the key rules in code (scope, no dashes, one screenshot per page, deploy and push only on your marker, letters only to your list of archives, no session end without a log entry), an example `.claude/settings.json` and a tab opener: [rodopis/setup.md](rodopis/setup.md).

## Install

**Use the repo as your research folder:**

```
git clone https://github.com/terezakohutova/rodopis-genealogy-agents
cd rodopis-genealogy-agents
claude
> continue my family tree with Ema Destinnova as the first person
```

Needs [Claude Code](https://claude.com/claude-code) and Python 3 with Pillow (`pip install pillow`), which the members use to crop scans and finish portraits. The web builder and the gate need only the standard library.

**Or add it to a project you already have:** copy `.claude/agents/`, the `rodopis/` folder and `rodopis.config.md` into its root, and `web/` if you want the ancestor website.

Your own research goes to `genealogy/`, which `.gitignore` keeps out of git together with GEDCOM files and DNA exports. Keep it that way unless the repo is private: it is personal data about real families.

## Example run: Ema Destinnová

The opera singer Ema Destinnová (1878-1930) is the example person in [examples/ema-destinnova-1878/](examples/ema-destinnova-1878/). She is a public historical figure, and her press coverage is digitised. The run started from a `status.md` with five facts taken from encyclopedias, none of them yet from an original record.

Two members ran blind: a fresh agent each time, given only its definition file from this repo and the brief, without this README or any expected output. Their output is saved unedited in [research/](examples/ema-destinnova-1878/research/):

| Run | Agent | Brief | Output |
|---|---|---|---|
| 1 | rod-auditor | start-of-person audit | [01-audit.md](examples/ema-destinnova-1878/research/01-audit.md) |
| 2 | rod-tisk | point 5: death notices and obituaries of 1930 | [02-press.md](examples/ema-destinnova-1878/research/02-press.md) |

What came out:

- **rod-auditor** marked all 12 points as missing, because nothing was yet backed by an original record. It assigned each gap to the right member and refused the portrait badge.
- **rod-tisk** found 1930 death and funeral reports in the Czech and German-language press, each with title, date, page and a Kramerius or ANNO identifier. It listed four conflicts between the papers: birth date 26 or 27 February, death on the 28th or the 29th, stroke or heart attack, funeral on 3 or 5 February. It also noted that most reports copy one news-agency report, so they are not independent sources. It ruled out a senator who died the same night and appeared in the same columns, and it handed off two leads (a sister named in the funeral report, the hospital death register).
- **Where it overshot:** rod-tisk used 44 tool calls by the harness count (its own estimate said about 34) against a cap of about 40, and its output ran past the 600-word target.

What these runs show and what they do not: they show that the definitions load, keep their output format and rules, and find real, checkable pointers. They do not show that every pointer is right; in the workflow, the lead verifies each one against the original before anything is entered.

## Tests

```
python -m unittest discover -s tests -v
```

Standard library only. The checks: the whole team is there and Claude Code can load each agent; only the lead starts other agents, and only the lead and rod-web have the browser; every `rodopis/` and `web/` document an agent or doc points to exists; the builder builds the example and the gate passes it, and the gate fails a page with a dash or a duplicate image; every agent carries the rules on living people and untrusted content. The repo's own files also carry no local paths, e-mail addresses, GEDCOM files or DNA exports.

## Contributing

Conventions for agents and docs: [rodopis/CONVENTIONS.md](rodopis/CONVENTIONS.md). New source know-how for other countries is very welcome; keep it in the member whose topic it is and in the sources matrix.

## License

[MIT](LICENSE)

---

<sub>Part of <a href="https://github.com/terezakohutova">Tereza Kohutová's collection</a> of tested tools for marketing work with Claude Code.</sub>
