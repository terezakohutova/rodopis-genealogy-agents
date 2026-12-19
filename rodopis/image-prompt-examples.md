# Image prompts that worked

Worked examples behind the original site, rewritten with fictional people and places. Use them with [chatgpt-in-chrome.md](chatgpt-in-chrome.md) (how to run them) and [images.md](images.md) (what may be generated at all). Every prompt goes into a new chat with the style reference attached ([../web/assets/style-reference/](../web/assets/style-reference/), or your own finished painting).

Deceased people only. No generated image of anyone who may be alive, not even as a figure in the background.

## Common ending for every painting

Add this to every painting prompt. It is what made the paintings of one site look like one book:

```
In exactly the painterly style, palette and grain of the attached style reference: muted colours, visible brushwork, slight paper grain, the figure lit by the same light as the scene. One unified painting: the figure is painted into the scene, not pasted or cut out. The FACE must match the attached real photo exactly (face shape, nose, eyes, ears, hairline, age as stated); do not beautify or smooth it. No text, no watermark, no frame. Wide 16:9.
```

Lessons behind it: without "do not beautify" the face came out younger and smoother; without "muted colours" a warm sepia; without a calm side the text card had nowhere to sit.

## 1. Painted header scene with the person's likeness (the top of the page)

Attachments: (1) the best face photo, (2) a period postcard or photo of the place, (3) the style reference.

```
A small Bohemian market town around 1905, the square with a church tower and low houses (see the second attached image), early autumn morning, light mist.
LEFT third: the schoolteacher, a woman of about 35, walking towards the viewer across the square, dark long skirt, light blouse with a high collar, a shawl, a bundle of exercise books under her arm, hair pinned up.
Face: the woman in the first attached photo (oval face, straight nose, high forehead, hair parted in the middle), aged to about 35.
Right 55% calm: plain house fronts and an empty square, no carts, no other people facing the viewer.
[common ending]
```

Then: the text card of the page sits on the calm side. Caption: "Painting with her likeness: face after the photo of 1898, the square after a postcard of about 1905."

## 2. Painted background without the person (scene of a chapter)

Attachment: the style reference only.

```
A painted illustration for a family history page, wide 3:2. The inside of a small village smithy around 1880: anvil, bellows, horseshoes on the wall, glow of the forge, a window with grey daylight.
People only from behind or as small figures without faces, at most two. Leave the left third calm and plain for a figure and a text card.
No text, no signs with readable words, no modern objects, no recognisable real people.
Match the style of the attached reference exactly.
```

The person then stands in front as a coloured cutout from a real photo, or the whole scene is made as one painting with the likeness (example 1). Caption: "Illustration (AI): a village smithy, general, not the actual place."

## 3. What they wore / what they worked with: a sheet of objects on green

Attachments: the object sheet reference ([../web/assets/style-reference/objects-sheet-green.jpg](../web/assets/style-reference/objects-sheet-green.jpg)) and, for each piece, a museum photo of the same type and period as a model of the shape.

```
A single wide sheet 1536x1024 on a flat pure green background (#00FF00), objects laid out side by side with clear gaps, none touching or overlapping, each object whole and seen from the front, painterly gouache illustration exactly like the attached style sheet, warm light from the left, soft shadow only under each object (not on the background). No people, no hands, no text, no letters, no numbers, no labels, no watermark, no frame.
Objects: (a) a man's brown felt hat with a darker band, about 1910, (b) a silver pocket watch on a long chain, lid closed, (c) a scythe with a wooden snath, (d) a pair of brown leather knee boots.
Shapes after the attached museum photos; nothing added.
```

Then: `python rodopis/tools/green_key.py sheet.png outdir/ --split` gives one transparent PNG per object. Caption: "Drawing (AI) after a museum piece: <museum, inventory number>." Clothes come from the person's own photos where they exist (the hat on the wedding photo), museum pieces only as the model of the shape.

## 4. Faithful colouring of an old photo (no change to the face)

Attachment: the original scan, as large as you have it.

```
Colourise this photograph faithfully. Keep every face exactly as it is: same features, expression, proportions and age; do not retouch, sharpen, beautify or redraw anything. Do not add or remove anything, do not change the crop, the pose, the clothes or the background. Natural period colours only: skin, hair and eyes as they would plausibly be, clothes in muted early 20th century dyes. The result must look like the same photograph, only in colour.
```

Check it side by side with the original; any drift in a face means a new chat. Caption: "Coloured from the photo of 1912, <source>." Keep the black and white original in the album too.

## 5. Silhouette badge (no photo survives)

Attachment: a finished badge as the frame reference (or use the generic ones in [../web/assets/silhouettes/](../web/assets/silhouettes/) and skip this).

```
Create a square 1:1 image, 800x800, as a profile picture for a family tree.
Style: an authentic 19th-century cut-paper silhouette portrait, solid black, clean cut details only in the outline. No face details inside the silhouette.
Subject: a modest village smallholder around 1880, about 45, head and shoulders in side profile facing right, flat cloth cap, thick moustache, plain dark work jacket over a collarless shirt. Ordinary, unpretentious, not wealthy.
Composition: the silhouette centred in a circle like a portrait medallion, shoulders cut by the bottom of the circle, plain warm beige background. No text, no signature, no watermark.
```

The appearance is illustrative, not documented: say so in the caption ("Silhouette, no photo survives"). Sex and age come from the records, clothes from the occupation and period.
