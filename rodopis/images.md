# Images for a family book or website

How to illustrate a person's life story (a web page per ancestor, a printed family book) with real material first and generated images second, without passing anything off as an original. The portrait badge has its own file: `rodopis/portraits.md`.

## Order of preference

1. **Real material:** the person's own photos, documents, signatures, postcards and photos of the places, houses, workplaces and churches from the right years.
2. **Edited real material:** cutouts of people, objects and details from real photos; colourised versions of real photos made faithfully from the original, nothing added.
3. **Reconstruction from a photo:** the person's real face (taken 1:1 from a photo) in a role they documentably had, for a scene for which no photo exists.
4. **Generated illustration:** a painted background or an object drawing in your fixed style, only where no real source exists. A few per page, never on every section.

Never: icons, placeholder drawings or empty frames instead of an image; a face invented without a photo; suffering (persecution, camps, executions) illustrated by AI; any generated image of a living person.

## The two-layer method for scenes

A scene that works has two layers: a **painted background** in one fixed style, and **the real person in front**.

1. **Background:** a painted illustration from an image tool, in your brand style (see the palette below), showing the trade or place of the chapter (the smithy, the schoolroom, the village square, the workshop). People in the background only from behind or without faces. Where a real period postcard of the place exists, it can be the background instead.
2. **Front:** the person as a **cutout from a real photo** (colourised if needed), or a **reconstruction from a photo in a documented role**: face 1:1 from the photo, body, clothes and tools from the role (the blacksmith at the anvil, the teacher at the blackboard), a full figure with a transparent background.
3. **The contrast is the point:** flat painted background, photographic figure in colour. The figure may be cropped on purpose (to the waist, coming in from the edge); it must never be cut by accident (head, face or hands cut off by a text card or the frame). Place it in a calm part of the background, not over its main motif. Check the layout at a desktop width (about 1366 px) and a phone width (about 390 px).
4. **Every chapter its own pair:** a different background and a different figure or pose. The same photo or cutout is not used in two scenes of one page.
5. **Group photos can be taken apart** into single figures (faces 1:1) and placed in livelier scenes, for example children playing with toys of the period. Only for people who cannot be living today; a child who may be living keeps only the name and an unedited childhood photo.
6. **Details around the scene:** cut small things from the person's photos (flowers from a bouquet, a hat, a badge, a tool, a letter) and scatter them around the scene and over section edges with a soft shadow; it gives the page depth.

**Or one painting with the likeness.** For the header and the main scenes the original site moved from a cutout pasted on a painting to a single painting in the site style with the person's likeness (face after the real photo, as in [image-prompt-examples.md](image-prompt-examples.md), example 1). It looks like one picture, not a collage. The real photos then go whole into the album or a frame. Both ways are allowed; never mix both on one scene.

**What fails:** one photoreal generated image with person and background in a single picture. The background comes out vague (a blurry street that is nowhere), the style does not match the rest, the figure sits oddly and loses a piece. Redo such scenes in two layers.

## Captions say what is real

Every image gets a caption that says what it is and what it is based on. The reader must never take a generated image for an original.

| Image | Caption pattern |
|---|---|
| Real photo | "<who>, <place>, <year>. Photo: <source>." |
| Colourised real photo | "Colourised from the photo of <year>, <source>." |
| Cutout | "Cutout from a family photo of <year>." |
| Reconstruction | "Reconstruction from a photo: face after the photo of <year>, <role> after <document>." |
| Background | "Illustration (AI): <motif>, general, not the actual place." |
| Object drawing | "Illustration (AI): <object> after <museum item or photo>." |
| Period example | "Period example of <object>, not the person's own." |

Captions say what and after what; internal style notes ("in the style of page X") do not belong in a caption.

## Rules for specific material

- **Signatures and handwriting.** Where the person signed something (marriage entry, census sheet as head of household, application, letter, postcard), crop the real signature and use it large as a graphic element, with a caption naming the document. Clean crop: paper lightened, no surrounding text; on a paper-coloured page a multiply blend makes it sit on the page. Only the person's own hand: the registrar's handwriting of their name is not their signature.
- **Never crop a whole set of sources in bulk to hide a defect.** When many images share a flaw (a viewer button, an auction label, a stamp), fix each image on its own (retouch the area in paper colour, or a crop chosen for that image) and compare each result with the original: one percentage for all cuts off printed titles, towers and edges in some of them. Keep the originals.
- **Objects: from photos to the concrete item** (rule 17). First documents and items that follow from documented events, with an image of the same type and year; then the person's own items seen on photos (make, model, colour, era); then try to find the very item. A comparison item is called "similar" only if its shape really matches; otherwise "period example". Museum objects are either cut out cleanly (the whole object, well lit, neutral background) or drawn as a graphic in your style after the museum item, with the item named in the caption; a badly cut out dress or tool looks worse than no image.
- **Documents held in hand** (a photo of a certificate on a table): straighten the perspective and crop away the hand and the table, but never retouch the content.
- **A changed image gets a new file name** (`-v2`, `-v3`) and every reference changes with it, or caches keep showing the old one.
- **The whole entry.** Crops of records follow rule 6: all columns, margins and the continuation, rather a bit too much than cut off.

## Licences on a public site or in a published book

A private, password-protected family site is your own business. Anything public follows these rules:

- **Use only:** your own photos and scans of your own family material; public domain works (in most of Europe the author died more than 70 years ago; check the rule of your country and of the country of origin); works under a licence that allows it (CC0, CC BY, CC BY-SA), with the attribution the licence asks for. Non-commercial or no-derivatives licences only as allowed (no cutouts or colourising under ND).
- **Archive and memorial database photos:** their terms of use decide; copy them as written on the source page. Many allow private research only.
- **Write the licence and source next to every image** in the image list, before it goes on a page.
- **AI images derived from real photos of real people only for deceased people,** and labelled as reconstruction. Never of living people, also not as a background figure.
- **Living people in group photos:** blur or crop them out on a public page, or leave the photo out.

## Per-person image list

Keep one list per person, `genealogy/people/<slug>/images.md`, so every image can be traced:

```
# Images: <name, years>

| File | Scene / chapter | Where it goes | Caption | Based on (fact, source) | Real / edited / reconstruction / AI | Licence, credit | Made in (tool, chat, date) |
|---|---|---|---|---|---|---|---|
| scenes/03-smithy-bg-v1.png | ch. 3, the smithy | header of ch. 3 | Illustration (AI): a village smithy, general | occupation blacksmith, register 1868 | AI | own | image tool, new chat, <date> |
| scenes/03-smith-figure-v2.png | ch. 3 | in front of the smithy | Reconstruction from a photo: face after the photo of 1895, blacksmith after the register | photo 1895 (family), register 1868 | reconstruction | own photo | image tool, <date> |
| sig-marriage-1872.png | ch. 2 | next to the wedding text | Signature from the marriage entry, 1872 | marriage register | real | public domain | crop |
```

## Your style and palette

Pick one style and one palette for all generated images and write them into a short style file; every prompt repeats them. Change the example values to your own:

| Token | Role | Example |
|---|---|---|
| `{PAPER}` | page and background paper | `#EFE7DA` |
| `{INK}` | text and dark lines | `#2E2925` |
| `{ACCENT}` | the one strong colour, at most 10 to 15 % of a picture | `#A65A32` |
| `{SECOND}` | a calm second colour | `#3F5B63` |
| `{METAL}` | small highlights | `#B0904E` |

Style line used below as `{STYLE}`, for example: "gouache and oil painting on textured paper, torn paper edges with a thin `{ACCENT}` and `{SECOND}` stripe, palette {PAPER}, {INK}, {ACCENT}, {SECOND}, {METAL}, calm, painterly, low detail". Keep one finished picture as the style reference and attach it to every prompt; if a new picture drifts from it, generate again in a new chat.

## Prompt templates

Each prompt goes into a new chat, with the style reference attached. Generate once; do not work around a refusal.

**Background scene**

```
A painted illustration for a family history page, landscape 3:2. {STYLE}.
Motif: <the trade or place of the chapter, e.g. the inside of a small village smithy with an anvil, bellows and horseshoes>, <region>, around <year>.
People only from behind or as small figures without faces, at most two. Leave the <left / right> third calm and plain for a figure and a text card.
No text, no signs with readable words, no modern objects, no recognisable real people.
Match the style of the attached reference exactly.
```

**Figure reconstruction** (deceased people only; attach the face photo, then the style reference)

```
A full-figure image with a transparent background. The person in the first attached photo, face reproduced exactly as on the photo (features, proportions, age), in full natural colour.
Role: <documented role, e.g. a village schoolteacher standing at a blackboard with a pointer>, around <year>, clothes and tools of that role, period and region.
Pose: <in motion, e.g. turning to the class>. Whole figure from hair to shoes, nothing cut off.
Photographic, realistic, not painted. No background, no text.
```

**Period moodboard** (to choose the look of a chapter)

```
A calm, minimal moodboard sheet, vertical 2:3, with at least 40 percent of the sheet left plain. Only five elements on a simple grid: one large hero element (a poster or print layout of the era), one typographic specimen with a single word in invented lettering, one small ornament, one paper or material texture swatch, and one strip of exactly 4 flat colours.
Era: <years and region, e.g. 1890 to 1914, Central European Art Nouveau: flowing lines, floral ornament, soft gold, sage, dusty rose, ivory>.
Flat, clean, low detail, no clutter, no readable text, no logos, no modern elements, no recognisable real people.
```

**Object in your style**

```
A single object drawn as an illustration for a family history page, square 1:1, on plain {PAPER} background with a soft shadow. {STYLE}.
Object: <e.g. a pocket watch of about 1900, silver case, enamel dial>, drawn after the attached <museum photo / family photo>, same shape and proportions, nothing added.
No text, no other objects.
```

**Tree illustration** (for a chart or a cover; names are set later as text over the image, never by the image tool)

```
A clean, calm, timeless family tree illustration, vertical 2:3. One tree with two main boughs rising from one trunk (left bough the father's line, right bough the mother's line), roughly symmetrical. Exactly <11 to 15> blank round medallions on the branches with clear space between them (no text, no faces), a plain blank ribbon banner at the bottom, at least 45 percent of the canvas plain.
At most 4 colours plus paper: {INK}, {ACCENT}, {SECOND}, {METAL} on {PAPER}. Flat or softly shaded, no landscape, no figures, no animals, no ornamental borders, no dense leaf texture, no text.
Add gentle depth: a slightly darker, smaller back layer of branches, soft shadows under the medallions.
```

## Before an image goes on a page

- Open it and look: whole object or figure, face complete and unhidden, style matching the reference, no modern items, no invented text.
- Caption written, licence and source in the image list.
- The page as a whole: compare it with your best finished page at the same width; if it does not look like the same book, it is not done.
