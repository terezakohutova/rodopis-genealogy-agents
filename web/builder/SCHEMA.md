# Data schema for the builder

`build.py` reads one data folder:

```
DATA_DIR/
  site.json              site title, palette, gate settings
  people/<slug>.json     one file per person
  img/                   every real image the pages use
```

A complete fictional example is in [example/](example/). Keep your own data in `genealogy/web/` (ignored by git, see [../README.md](../README.md)).

## Image entry (used everywhere an image appears)

```json
{"src": "img/kamenice-college-1890.jpg", "alt": "Front of the college", "caption": "The college, about 1890", "source": "Postcard, public domain"}
```

| Key | Required | Meaning |
|---|---|---|
| `src` | yes | path under `img/` in the data folder. `placeholder:Some label` makes a small generated SVG instead (for examples only) |
| `alt` | yes | what the image shows, for screen readers |
| `caption` | no | one sentence shown under the image |
| `source` | yes | where it comes from: archive and reference, collection, licence, "own photo", "illustration made for this page". Shown under "i" |

The builder stops with an error when `alt` or `source` is missing or the file does not exist. A changed image gets a new file name (`-v2`), never the old name (caches keep the old file).

## site.json

| Key | Meaning |
|---|---|
| `title` | site title, shown in the top bar and the index |
| `notice` | optional line under the top bar (the example uses it to say it is fictional) |
| `lang` | HTML language code |
| `noindex` | `true` (default) adds `robots noindex, nofollow` to every page |
| `reference_page` | slug of the page the owner picked as the bottom line for the gate ([../quality-gate.md](../quality-gate.md)) |
| `palette` | `paper`, `paper_hi`, `ink`, `accent`, `accent_2`, `night`, `rule`: become CSS variables in `css/site-<hash>.css` (the name changes with the content, so caches never serve an old stylesheet). The defaults are placeholders; pick your own |
| `fonts` | `heading`, `body`: CSS font stacks. Self-host web fonts if your host's content security policy forbids CDNs |
| `gate.banned_phrases` | research-gap statements that must not appear on a page or the index, in text, alt or title (case, entities, invisible characters, Unicode forms normalised). Defaults: "we don't know", "is unknown", "not known", "nevíme", "není známo" and similar; bare "unknown" is not banned |
| `gate.allowed_phrases` | phrases removed before the banned check, e.g. "Tomb of the Unknown Soldier" |
| `gate.hero_banned` | regular expressions matched against the hero images' file names and classes (not alt text): maps, street view, satellite |
| `gate.min_docs_per_chapter` / `gate.warn_docs_per_chapter` | document crops per chapter: fail below the first, warn below the second |

## people/&lt;slug&gt;.json

`<slug>` is `firstname-lastname-birthyear`, ASCII, lower case, as in [../../rodopis/CONVENTIONS.md](../../rodopis/CONVENTIONS.md).

| Key | Required | Meaning |
|---|---|---|
| `slug` | yes | file name of the page |
| `gate` | yes | `passed` only after a fresh run passed the full gate. Anything else builds `_preview-<slug>.html`, linked from nowhere |
| `branch` | no | group in the index menu |
| `name`, `years` | yes | full name and life years (`1871-1939`, plain hyphen) |
| `title` | yes | title with the role, e.g. "The schoolteacher of Vrbna Lhota" |
| `relation` | yes | one line: who this is to the owner of the tree |
| `facts` | yes | exactly three short facts that make this person unique |
| `pronoun_subj`, `pronoun_obj` | no | used in two section labels ("Where she lived"); default "they", "them" |
| `hero` | yes | `background` (image), `figures` (list of images: cutouts or reconstructions from real photos), `signature` (image of a real signature, only if the person wrote it) |
| `map` | no | `title`, `image` (the drawn route), `places`: list of `name`, `years`, `text`, `then` (period image), `now` (small today image) |
| `addresses` | no | list of `address`, `years`, `text`, `then`, `now`. A missing image stays an empty hatched space, never a sentence |
| `chapters` | yes | list, 5 to 7 where the sources allow (see below) |
| `wore` | no | `title`, `intro`, `items`: list of `image`, `name`, `text`. Always rendered before the closing scene |
| `closing` | yes | `background` (grave or last photo), `title`, `text` (list of paragraphs) |
| `people` | yes | list of groups: `group` (Parents, Siblings, Spouse, Children, Grandchildren) and `people` |
| `sources` | no | list of source titles for the end of the page |

### Chapter

| Key | Required | Meaning |
|---|---|---|
| `title`, `years`, `place` | yes | the header shows "Chapter N, years", the title and the place with address |
| `header` | yes | image of the place for the chapter header; a different one for every chapter |
| `scene` | no (aim for one per chapter) | `background` (painted or period image of the place), `figures` (list), `card_title`, `card` (paragraphs on the paper card) |
| `series` | no | `title`, `images`: three or more images of one place or one day, shown as a strip |
| `story` | yes | list of claims: `text` (one or a few sentences) and `docs` (list of document crops that prove it, shown beside the text, zoom on click) |
| `voice` | no | the person's own words: `quote`, `from`, `source` |
| `episode` | no | one episode step by step (scrollytelling): `title`, `steps`: list of `image`, `text` |
| `divider` | no | a large cutout as a divider between chapters |

### Person in `people`

Deceased: `name`, `years`, `relation`, `badge` (image), optional `slug` (linked only if that page passed the gate). `years` must show the death: `1840-1902`, `1790-?`, `3. 5. 1840 - 2. 1. 1902`, `* 1840 † 1902`, `1840-c.1902`, `ca. 1790-ca. 1850`. When the death year is not known, write `"deceased": true` (no year needed, no sentence about it). A person with neither fails the gate as "may be alive": flag them living instead.

Living: `name`, `relation`, `"living": true`, optional `childhood_photos` (list of images with a `source` that names no one; the alt text is always "Childhood photo"; no caption, no year). Nothing else: no years, no places, no link. The builder shows only the first word of the name, the relation and the photos, whatever else the entry holds, and prints a warning; `gate.py` fails a page whose HTML shows more. Setting `living` is the researcher's job: anyone not known to be dead is flagged living. The gate cannot recognise a living person who is not flagged, except one listed without a death year.
