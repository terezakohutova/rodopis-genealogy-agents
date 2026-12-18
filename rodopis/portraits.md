# Portrait badges

The portrait badge is the round picture a person gets in the tree: a face or a silhouette inside a coloured ring on a plain background. It marks an ancestor whose research is finished (rule 18 in `rodopis/rules.md`). This file is the whole workflow: who qualifies, photo or silhouette, the uniform frame, generating in an image tool, finishing with `rodopis/tools/badge.py`, checking and naming.

## Who gets a badge

1. **Deceased only.** A death date in the tree, or a documented death (burial record, transport list, memorial database). Without that: no badge, "NOT ALLOWED: death not documented". Living people never get one, and nothing is generated from their photos.
2. **Fully done.** rod-auditor says "BADGE: allowed". You may decide to badge every deceased person of a branch before the research ends (for example to see at a glance who is still missing); write that decision into `genealogy/tree-status.md` so the agents follow it, and keep researching those people.
3. **Waiting for an archive does not block it** (rule 10). A person clearly not living today whose death record is only requested counts as done for this point.
4. **Unknown age at death** (only a baptism or a childhood census): make an adult silhouette. If a child death turns up later, swap the badge.
5. **A badge is never taken down.** If someone has a badge but gaps, the gaps become tasks.

## Photo or silhouette

| Situation | Badge |
|---|---|
| Any real photo of the person exists: a studio portrait, a crop from a group or family photo, an ID card, a memorial database photo | A **colour reconstruction from the photo**: the same face, the age as on the photo, full natural colour. Never a silhouette. |
| No photo of the person at all | A **period cut-paper silhouette**: solid black, no face, no invented features. |

- **Identity first.** On a group photo, rod-fotky confirms who is who before anyone crops a face.
- **A crop is not a badge.** A plain circular crop or a frame around the original photo is not the finished badge; the badge from a photo is the colour reconstruction, so that every badge in the tree looks alike. A sepia or black and white result is a redo.
- **Nothing that is not in the tree.** Uniform, jewellery, head covering, hairstyle only as documented (religion, status, occupation, era), not by impression. Modest by default: ordinary clothes of the person's class and region, not studio fashion.
- **Never a hand-drawn vector silhouette.** It looks cheap next to the generated ones; use the image tool.

### Silhouette details

- **Direction:** a man faces right, a woman faces left, so a couple looks at each other.
- **Sex from the card's links, not from the name.** A card like "Unknown Novák" is often an unnamed wife: if the card shows a husband, or the person is the mother of the children, it is a woman; if it shows a wife, or the person is the father, a man. Surname endings and given names mislead. If the links disagree with an earlier decision, ask the researcher before uploading.
- **Age variants:** adult man, adult woman, child (died under about 15), girl (a child known to be female), baby (died under about 1 year; no sex shown). A child who has an adult silhouette in the tree gets the child variant everywhere the badge is shown.
- **Variety without invention.** Silhouettes of one family should not be clones: vary hairstyle, beard, cap or headscarf type and posture within what fits the person's era and status. Check that men look like men and women like women; image tools tend to blur the two when given many finished badges as references (see "References" below).
- **Style:** solid black, no white lines or drawn details inside the silhouette, not brown.

## The uniform badge (same badge everywhere)

Every badge has the same frame, so the tree, the website, the book and printed charts look like one set:

| Part | Standard | Where it is set |
|---|---|---|
| Size | 800 x 800 px square | `rodopis.config.md`: `portrait_size`; `badge.py --size` |
| Ring colour | one colour for the whole tree | `rodopis.config.md`: `ring_colour`; `badge.py --ring` |
| Ring position | outer edge almost at the image edge (about 97 % of half the side) | `badge.py --ring-outer` |
| Ring thickness | about 2.75 % of the side (22 px at 800) | `badge.py --ring-width` |
| Background | one warm paper tone in the corners outside the ring, never pure white | `badge.py --background` |
| Signature | optional, tiny, along the bottom of the ring in a lighter tone of the ring colour; never over the face | `rodopis.config.md`: `signature`; `badge.py --signature` |

- **The same file everywhere.** The badge a person has in the tree is the badge on every page, list, chart and menu of a website or book. No monograms, no initials, no empty circles, no separate crops or other frames for the same person. On a web page show it with no extra border, only a circular clip.
- **A changed image gets a new file name.** When a badge is redone, save it as `<slug>-badge-v2.jpg`, `-v3` and so on, and change every reference. Browsers, CDNs and password gates cache images by name; a file replaced under the old name keeps showing the old picture for hours.

## Step by step

| Step | Who | What |
|---|---|---|
| 1 | rod-auditor | "BADGE: allowed", or the person already has a badge that needs a fix |
| 2 | rod-portrety | Checks the rules above, gathers every photo of the person (`genealogy/people/<slug>/**/*.jpg`, `*.png`, the tree gallery as the lead reports it) |
| 3 | rod-portrety | From a photo: crops the face with Pillow into `portrait/work/`. Writes the prompt from the template below |
| 4 | the lead or the researcher | Generates the image in a browser image tool (for example ChatGPT): a new chat, the face crop and the reference badge attached, the prompt pasted, the result downloaded. rod-portrety has no browser and never generates |
| 5 | rod-portrety | Finishes with `badge.py` (re-rings, resizes, adds the signature), runs `badge.py --check`, opens the result and compares it with the original photo |
| 6 | rod-portrety | Returns the package: file, original, caption, verdict |
| 7 | the researcher | Picks a variant, unless they said "upload straight away" |
| 8 | the lead or the researcher | Sets it as the profile picture (not as an extra gallery photo), reloads the profile and checks it shows |

What is automated: the face crop, the prompt, re-ringing, resizing, the signature, the ring and colour measurement, the comparison sheet. What stays with a person: generating in the image tool (the lead with its browser, or you), choosing a variant, uploading, and every decision about who is deceased or which sex a silhouette has when the card does not say.

### Generating in the image tool

- **One badge per new chat.** Image tools follow what they made earlier in the same chat more than the reference you attach; a series in one chat drifts (colours shift, the ring thins, the silhouette turns brown).
- **References.** Always the same fixed reference badges (one for men, one for women, one for children), never a newly generated badge as the next reference: a copy of a copy drifts further each time. For adult silhouettes, attaching several finished badges can make men and women look alike; then attach only an empty frame (a badge with the inside left plain) and describe the person in words.
- **Refusals.** Some tools hesitate with a photo of a real person. State truthfully that it is a private family photo of a deceased relative and the result is for a family tree.
- **Shared or work accounts.** Delete the chat and the uploaded crops after downloading, and only with the account owner's agreement. Deleting a chat does not always delete its uploaded files.
- **Downloads.** When several sessions share one browser, take the generated file by "new since my last listing" of the downloads folder, never "the newest file", or one person's badge ends up on another.

### Prompt template: reconstruction from a photo

Attach the face crop first, then the reference badge.

```
Create a square 1:1 image as a profile picture for a family tree.
Portrait: a faithful, realistic reconstruction of the person in the first attached photo. Keep the exact face, features, proportions and age as on the photo. Full natural colour: skin, hair, eyes and clothing coloured realistically as they would have looked, not sepia, not black and white. Smooth natural skin, no pixel texture. Clothing as on the photo, nothing added.
Composition: head and shoulders, face centred and large, shoulders cut by the bottom of the circle.
Frame: plain background colour <BACKGROUND HEX> outside the circle, a ring in <RING HEX> about 3 % of the image width thick, reaching almost to the edge of the image, exactly like the second attached image.
No text, no watermark, no signature.
```

### Prompt template: silhouette

Attach the reference badge (or, for adults, the empty frame).

```
Create a square 1:1 image as a profile picture for a family tree.
Style: an authentic period cut-paper silhouette portrait in side profile, as cut by a skilled silhouette artist. Solid black silhouette, no white lines or details inside it, no eyes, no features; only the outline tells the story.
Subject: <one paragraph, see below>
Composition: head and shoulders centred inside the circle like a portrait medallion, shoulders cut by the bottom of the circle.
Frame: plain background colour <BACKGROUND HEX>, a ring in <RING HEX> about 3 % of the image width thick, reaching almost to the edge, exactly like the attached image. Outside the ring the same background colour.
No text, no watermark, no signature.
```

Subject paragraph, built only from facts in the tree (occupation, status, era, region, religion, town or village); appearance is illustrative and the caption says so:

```
Subject: a modest <occupation> from a <village / small town> in <region>, around <year>, about <age> years old. Head and shoulders in side profile facing <right for a man / left for a woman>. <Hair, beard or head covering that fits the era and documented status>, plain <garment of the period and class>, no jewellery. Ordinary, hard-working, unpretentious look, not wealthy, not studio fashion.
```

Examples: "a village blacksmith in a lowland region, around 1870, about 45 years old ... flat cloth cap, full moustache, plain dark work jacket over a collarless linen shirt"; "a small-town schoolteacher, around 1910, about 30 years old, facing left ... hair pinned in a low bun, uncovered, plain high-collared blouse". Children: "a boy of about 8 ... short boyish hair, plain jacket"; a baby: "an infant in a simple bonnet, no sex shown".

If the tool spoils the signature, generate with "No text" (as above) and let `badge.py --signature` add it.

## Finishing with badge.py

`rodopis/tools/badge.py` needs Python 3 and Pillow. It writes PNG, WebP or JPG by the output extension.

```
# a face crop or a real photo: square crop around the face, circle, standard ring
python rodopis/tools/badge.py work/face.jpg portrait/josef-novak-1871-badge.jpg --center 0.5,0.4

# the image tool's output, which has its own ring: keep only what is inside it, draw the standard ring
python rodopis/tools/badge.py work/raw.png portrait/josef-novak-1871-badge.jpg --rering --signature "J.N. 2026"

# its ring came out in another colour
python rodopis/tools/badge.py work/raw.png out.jpg --rering --old-ring "#D9622A"

# a transparent silhouette or cutout: the background colour fills behind it
python rodopis/tools/badge.py work/silhouette.png out.png --center 0.5,0.5

# measure a finished badge: ring position, thickness, colour, colourfulness of the centre
python rodopis/tools/badge.py --check portrait/josef-novak-1871-badge.jpg
```

Colours and sizes come from flags (`--ring`, `--background`, `--size`, `--ring-outer`, `--ring-width`); put the values from `rodopis.config.md` there. Image tools often draw the ring smaller than asked (for example at 89 % of the edge instead of 97 %): `--check` says "ring too small" and `--rering` fixes it by cropping inside the old ring and scaling up.

## Checking the result

- **Open it and compare with the original photo** side by side: same face, same age, the colours natural. If the face drifted (another person, younger, prettier, a different nose or hairline) or the colours went sepia or grey, generate again in a new chat. Do not touch up a wrong face.
- **Measure, do not eyeball.** `badge.py --check` must say OK. Its colourfulness line flags a monochrome centre; for a reconstruction that means redo, for a silhouette it is expected.
- **A batch gets a contact sheet.** Put all new badges of a session on one sheet and look at them together, and compare each new silhouette with the others: near duplicates and swapped sexes show only side by side.
- **Before upload, look at the colours once more** (skin, hair, clothing). A badge without colour is not uploaded.

## Caption and files

- Caption, always: "AI reconstruction from a photo of <year>, not an original photo, made by <researcher>" or "Silhouette: no photo of this person survives; appearance is illustrative".
- Original: the path or source of the photo and its terms of use, copied from the source page as written.
- Files: `genealogy/people/<slug>/portrait/<slug>-badge.jpg` (from a photo) or `<slug>-badge-silhouette.jpg`; a redo `-v2`; raw downloads and variants in `portrait/work/`.
- Public use of a badge (a public website, a printed book) follows the licence rules in `rodopis/images.md`.
