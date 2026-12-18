# Quality gate for a person page

No person page is linked into the tree, the menu or the index, and none is deployed, until it passes this gate. The page system is described in [README.md](README.md).

## How the gate runs

1. **A reference page.** The owner of the tree picks one finished page they love as the bottom line ("reference page"). Its slug goes into `reference_page` in `site.json`. Every new page is measured side by side with it, at the same width, hero and scenes included. If the new page does not look like a page of the same book, it does not pass.
2. **A fresh run.** The run that built or fixed a page never passes it. It returns `GATE: waiting for review`. A new run of `rod-web` that did not build the page runs the gate. Until then the page stays a `_preview-` page.
3. **Script first.** `python web/builder/gate.py <out>` checks what a script can measure (marked **auto** below). It must print PASSED for the page before the eye check starts.
4. **Eye check.** At 1366 px and at 390 px, in Playwright or a browser: at most **one screenshot per page**; everything else with text reading (`read_page`, `find`, page text, DOM queries). Check overflow, cut faces, unreadable text over images, zoom on documents.
5. **Outcome.** `PASSED`: set `"gate": "passed"` in the person's JSON, rebuild, the page is linked. `NOT PASSED`: a list of what is missing, each item with its owner (`genealogy-agent` for facts and research, `rod-portrety` for portraits and badges, `rod-web` for layout, or the researcher for a decision or a family photo).

## Mandatory minimum

1. **Cutouts from real photos.** The person appears as coloured cutouts or faithful reconstructions from real photos, composed into scenes. The face never changes. Without a photo: a silhouette or an object of their trade; a face is never invented. (eye)
2. **Objects as graphics.** Clothing, tools and objects are drawings in the site style or a clean crop of a collection item with its label (museum, inventory number, licence); never a badly cut photo. (eye)
3. **Period images of places.** At least three. A map or street view is never the main image of a place, the hero or a scene; a photo of today only small, as "today", next to the period image. (eye; hero is **auto**)
4. **Story in chapters.** 5 to 7 named chapters, told as a story, not a catalogue of data; about 1,500 words where the sources allow. Each chapter with document crops beside its claims, at least one, three where they exist. (count and crops **auto**: fail below one crop, warning below three, warning outside 5 to 7 chapters or under 1,500 words)
5. **Scenes and series.** At least three scenes (place background, figures, paper card), each with a different figure or pose, and a series wherever several images of one place or event exist. (eye)
6. **Signatures and handwriting.** Wherever the person's own signature or handwriting exists, it is a prominent element with a caption saying where it comes from. A clerk's hand is not their signature. (eye)
7. **Family.** Parents, siblings, spouse and all children with badges and links. Living people: first name, relation and childhood photos only. (living people **auto**, see the table below: the builder shows only the first name, the relation and childhood photos with a fixed alt text, and the script checks the result; a person not flagged living needs a death mark or `"deceased": true`. Whether someone is alive is the researcher's call: the script cannot detect a living person who is not flagged.)
8. **Hero.** Title with the role, full name, relation line, a real image across the full width, three facts of uniqueness. (eye)
9. **Faithful colouring.** Every coloured photo is compared with its original. If the face, skin or clothing drifted, it is made again. (eye)
10. **No "we don't know".** No boxes or sentences about what is missing, no research history, no doubts about what the owner decided. (banned phrases **auto**, the rest eye)
11. **Technique.** No overflow at 1366 and 390 px; documents zoom on click; captions are sentences; every image has alt text and a source under "i"; no image used twice on a page; no empty bands; no em or en dashes; "what they wore" before death and burial; the page is linked from the index and the tree. (**auto**: zoom links on document crops, alt text, source lines, duplicates, dashes, order, links. **eye**: overflow, empty bands, captions read as sentences)

For a public site add: every image's licence fits ([README.md](README.md), Licences).

## What gate.py checks (auto)

Pages are builder output, so the script works from an allowlist: any element or attribute `build.py` never writes fails (script, style blocks, inline styles, video, object, input, srcset, picture, unknown attributes). That closes whole families of tricks (CSS `content`, posters, backgrounds) instead of chasing them one by one.


| Check | Result |
|---|---|
| an element or attribute the builder never writes | fail |
| a dash other than the plain hyphen (U+2010 to U+2015, U+2053, U+2212, U+2E17, U+2E1A, U+2E3A, U+2E3B, U+2E40, U+301C, U+3030, U+FE31, U+FE32, U+FE58, U+FE63, U+FF0D, and anything that normalises to one), also as an entity, in a page, the index or a text file they use (SVG, CSS, JSON) | fail |
| a banned phrase in the visible text, alt or title of a page or the index, or in a text file they use (`gate.banned_phrases`, minus `gate.allowed_phrases`); entities, NFKC forms, zero-width characters, soft hyphens, inline tags, odd spaces, curly apostrophes and case are normalised first | fail |
| an image outside a captioned figure, alt text or source line without at least three letters, an empty figure, an external image or stylesheet | fail |
| a document crop without a link to an existing full image (zoom on click); a chapter counts only crops with an image and a source | fail |
| the same image twice on a page, compared after normalising (`./`, `//`, query, fragment, percent escapes, case, srcset) | fail |
| a hero image whose file name or class matches `gate.hero_banned` (map, street view, satellite) | fail |
| a chapter with fewer document crops than `min_docs_per_chapter` | fail; below `warn_docs_per_chapter` a warning |
| a flagged living person (or anyone nested inside one) with more than a one-word first name, a relation over three words, any other text, a date or year (digits, month names other than the first name itself, years in words), a capitalised word other than the first name in alt text or captions, or a link | fail |
| a person not flagged living with neither a death mark in the years nor `"deceased": true`, or described as alive | fail |
| extra fields on a living person in the data (the builder does not show them) | warning |
| no closing scene, no "people around", "what they wore" after the closing | fail |
| a broken local reference (links, stylesheets, images, site-root paths), a page not linked from `index.html`, a `_preview-` page linked, an HTML page in the out folder that was not built from data | fail |
| fewer than 5 or more than 7 chapters, under 1,500 words | warning |

## Limits of the script

- It checks what the builder writes. A page edited by hand is checked against the same allowlist, so anything new fails rather than slipping through; extend the builder and the allowlist together.
- It cannot know that a person is alive. The `living` flag is the researcher's call: anyone not known to be dead is flagged living. The script only catches an unflagged person with no death mark.
- It cannot read images. A surname written inside a childhood photo, a map in a painting, a cut face: that is the eye check.
- Banned phrases are a list, not understanding. A research-gap sentence worded another way passes the script and must be caught by the fresh run.
- It does not judge licences, faithful colouring, captions as sentences, empty bands or overflow.

## Report

```
PAGE: <file>   GATE: PASSED / NOT PASSED (points 1-11: x / ~ / missing)
COMPARED WITH: <reference page>, 1366 and 390 px, how (Playwright or browser), screenshot path
GATE.PY: PASSED / NOT PASSED, warnings
MISSING (owner): <point> -> <member or the researcher>
```
