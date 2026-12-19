# The ancestor site

An optional last step of Rodopis: once a person is fully researched, they get their own page on a family website. One page per person, built from that person's research files, checked by a quality gate, linked into the family tree, and deployed only after the gate. The web agent `rod-web` ([../.claude/agents/rod-web.md](../.claude/agents/rod-web.md)) owns all of it.

- [quality-gate.md](quality-gate.md): the mandatory minimum every page must meet before it is linked
- [deploy.md](deploy.md): surgical deploy, build lock, the password check after every deploy
- [builder/](builder/): a working static builder, gate and deploy helper (Python 3, standard library only); data format in [builder/SCHEMA.md](builder/SCHEMA.md). Besides the person pages it builds the family tree on the index, `places.html` (all places on one old map) and `album.html`
- [builder/gedcom_tree.py](builder/gedcom_tree.py): GEDCOM export to the tree block of `site.json`, deceased ancestors only
- [hosting/](hosting/): Netlify set-up for the whole site behind a password (edge function, `netlify.toml`, security headers)
- [assets/](assets/): fonts (SIL OFL), generic silhouettes for people without a photo, two style references for image prompts
- [../docs/QUICKSTART-5-days.md](../docs/QUICKSTART-5-days.md): the whole thing in five days

## Try it

```
python web/builder/build.py web/builder/example out/
python web/builder/gate.py out/
```

Open `out/index.html` in a browser. The example person, Anna Nováková, is fictional, and so is every place, document and image on her page; the images are generated placeholders.

For your own site keep the data in `genealogy/web/` (ignored by git): `site.json`, `people/<slug>.json`, `img/`. Build into `genealogy/web/out/`, under the site's one lock whenever more than one session may work on it: `sh web/builder/locked-build.sh genealogy/web genealogy/web/out` (lock `genealogy/web/_build.lock`, see [deploy.md](deploy.md)). `out/` and `_deploy*/` are ignored by git too.

## The look

The defaults reproduce the original family site: a dark brown night background with a rust stripe and a rust "sun" behind the tree, cream paper cards with soft shadows and torn edges, condensed Archivo capitals for headings, EB Garamond for text, portrait badges in an orange ring, rust buttons. Paintings follow one style reference ([assets/style-reference/](assets/style-reference/)). Change colours and fonts in `site.json`; keep one look for the whole site.

## One page per person

A page is not a record card. It tells one life from childhood to the grave, so a reader who never met the person understands who they were. Every page is unique: a title with the person's role ("The schoolteacher of Vrbna Lhota", not just a first name), one line saying who they are to the owner of the tree, and three facts that only this person has. No two pages share a hero image or a main motif.

## Page rhythm

The same rhythm repeats on every page:

hero scene, then the migration map, then addresses then and now, then for **each chapter**: chapter header with the place, a scene with the person, a series or strip, the chapter's story with document crops; then the next chapter; at the end "what they wore", the closing scene, and the people around.

## Modules

| Module | What it is | Minimum |
|---|---|---|
| Hero scene | Full-width scene: the person as a coloured cutout from a real photo (or a reconstruction from a real photo) in front of their place. Title with the role, full name, years, relation line, three facts, and the **real signature** under the name | always; signature only if the person wrote it |
| Migration map | A drawn map of where life took them, with a card per place: period image large, today small | always, at least 3 places where they exist |
| Addresses then and now | Each documented address: the house then and today, small images | every documented address |
| Chapter header | "Chapter N, years", title, place and address, over a period image of that place | every chapter, a different image each time |
| Scene with figures | Two layers: a painted or period background of the place, the person in front (cutout or reconstruction), text on a paper card | one per chapter; a different pose or figure each time |
| Series or strip | Three or more images of one place or one day as a film strip or album | where 3+ images of one place or day exist |
| Story with document crops | The chapter's full text; beside every claim the crop of the document that proves it, zoom on click | at least 1 per chapter, aim for 3 where they exist |
| Own voice | A chapter told through the person's own words: a letter, an article, a statement | where their own text exists |
| Cutout divider | A large cutout of the person between chapters | 1 or 2 per page, not the hero cutout |
| Scrollytelling an episode | One episode step by step with newspaper or court crops | where a story from the press or a court file exists |
| What they wore | Drawings of the pieces they wore, one style for all, from their photos | always before the closing scene |
| Closing scene | The grave or the last photo | always |
| People around | Parents, siblings, spouse, all children (and grandchildren) with portrait badges and links to their pages | always |

## Whole-page design

Judge the page as a whole, scrolling from the hero to the end at 1366 and 390 px, not image by image.

- **Alternate full scenes and paper.** Full-width scene, then a paper section with text and documents, then a series, then the next scene. Never two text sections in a row without an image, never images without text.
- **One palette and one material.** Paper, ink, two accent colours, torn or soft edges, cards with a shadow. The palette is a set of placeholders in `site.json`: choose your own once and keep it for the whole site. No colours from outside it.
- **Typography.** Condensed capitals for headings, a book serif for text, small spaced capitals for labels. Every chapter heading carries its label "Chapter N, years" and the place.
- **Two-layer scenes.** A painted, flat background in the site style plus the photographic person in front. The contrast is intended. The face is never changed and never cut; a deliberate crop (to the waist, a portrait) is fine, an accidental one (head, face or hands cut by a card or an edge) is not.
- **People step out of the frame.** Cutouts stand on the lower edge of a scene or overlap the next section; they are not boxed in.
- **Documents as objects.** Crops of registers and newspapers lie like slips of paper with a light shadow, zoom on click, caption as a sentence.
- **Calm motion only.** A slow drift of the background at most. Nothing jumps. Respect reduced motion.
- **Small details.** Flowers, a hat, a badge, a tool cut from the person's own photos can sit around a scene to give it depth.

## Content rules

- **Facts only from the person's research files** (`genealogy/people/<slug>/status.md` and `research/`). Nothing invented, nothing guessed. The research grades confidence; the page simply tells what is established.
- **No "we don't know" on the page.** No boxes or sentences about gaps, no research history, no doubts about what the owner decided. A gap is empty space in the layout, not a sentence. Sources sit under a small "i" as readable document titles, not URLs or confidence grades.
- **Spouse and all children** are on every page. **Living people:** only first name, relation and childhood photos. Nothing else about living people anywhere on the site, ever. Flag anyone not known to be dead as living in the data (`"living": true`); the builder then shows only the first name, the relation and childhood photos, and the gate checks it, but no script can tell that an unflagged person is alive. Do not use photos of strangers who could be mistaken for family.
- **Life before death.** "What they wore" and the whole life come before death and burial.
- **Documents whole and uncensored.** Original documents are shown whole: cause of death, witnesses, officials. The rule about living people applies to the text we write, not to the photo of an original document; if the site is public, leave out documents that name living people instead of blurring them.
- **Linked or not done.** Every new page is linked into the tree and menu (index, the parent's page, the branch). A page that only exists at a URL is not finished.
- **Changed image, new file name.** Hosts, edge functions and browsers cache images. A changed picture gets a new file name (`-v2`, `-v3`) and the new name goes into the data, never an overwrite under the old name.
- **Real images first.** Cutouts and faithful colourings of real family photos, real places, old postcards and documents come first. A reconstruction (the real face in a role the person really had) is labelled "reconstruction from a photograph". Without a photo the face is never invented: a silhouette or an object of their trade instead.

## Licences

A site behind a password for the family is a private use. A **public** site is publishing, and then:

- your own photos, family photos you have the right to share, and your own drawings: yes;
- public domain (author dead more than 70 years in most of Europe, and anonymous works by age): yes, with the source;
- Creative Commons: only with the attribution the licence asks for, and not an NC licence on a site that sells anything;
- everything else (archive scans with reuse terms, museum photos, newspaper photos, other people's tree photos): only behind a password, or with written permission.

The deterministic gate checks that every image has a source line; whether the licence fits is part of the eye check.
