# Images in ChatGPT, driven by Claude in Chrome

How the images of the ancestor site are actually made: Claude (the lead agent or `rod-web`, the only ones with a browser) types the prompts into ChatGPT in the researcher's own Chrome, downloads the result and files it. What to ask for is in [images.md](images.md) and [image-prompt-examples.md](image-prompt-examples.md); badges in [portraits.md](portraits.md). This file is the craft of the browser part.

## Set-up

- **Your own ChatGPT account, signed in by you.** The agent never types a password. A paid plan is needed for any volume; the original site was made on ChatGPT Plus.
- **One ChatGPT project for the family tree** (e.g. "Family tree"). Every image chat goes into it, so they do not mix with other work and can be archived or deleted in one place. On a shared or work account delete the image chats and the files in the Library after downloading (deleting a chat does not delete its files in the Library).
- **Style reference ready on disk:** one finished painting and one object sheet you like. Examples of the original look: [../web/assets/style-reference/](../web/assets/style-reference/). Attach it to every prompt.
- **A working folder per person:** `genealogy/people/<slug>/images/` with `work/` for raw downloads and the image list `images.md` (columns in [images.md](images.md)).

## The loop, one image

1. **New chat for every image**, inside the project. An old chat drifts: style, face and colours slide towards what it made before.
2. **Clear the input first** (Ctrl+A, Delete), then type the prompt. Read it back from the field before sending: in a shared browser a half-written prompt from another session can stick to yours. ChatGPT has two editor fields in the page; use the visible one.
3. **Attach** the face photo (for a likeness), then the style reference. Say in the prompt which attachment is which.
4. **Send once and wait.** Generation takes about a minute. Do not send again while it works.
5. **Download** the result. To be sure which file is yours, list the Downloads folder before clicking Download and take only the file that appeared after it; never move a file you did not create.
6. **Check it against the original** (see below). If it fails, a new chat with a sharper prompt, not a correction in the same chat.
7. **File it:** move to `work/`, write the line in `images.md` (file, chapter, caption, based on, chat link, date), then prepare the web version (crop, size, new name `-v2` for a changed image).

## Limits

- ChatGPT stops generating images after a burst and tells you when you can continue. On the original project it was a few dozen images in about an hour (one evening: 28 badges in 70 minutes, then the limit), and the reset came after about three hours. The exact numbers depend on the plan and change; plan for it rather than fight it.
- At the limit: stop images, do text and layout, come back after the reset. A second image tool (Gemini on your own account) can fill in for paintings, but its look differs: a painting from it must still pass the same check against the style reference.
- **Never work around a refusal.** If ChatGPT refuses a prompt (a real name, a uniform, an execution, a child), rewrite the prompt without the trigger or drop the image. No tricks.

## Checking a result

Open the image next to its source photo and the style reference.

- **Face:** same shape of face, eyes, nose, mouth, ears, hairline, age. If anything drifted, it is not that person: make it again. A face that is "nicer" than the photo is wrong.
- **Colour:** full natural colour (skin, hair, eyes, clothes as the photo suggests), not sepia or grey, unless you asked for that.
- **Style:** looks like the same book as the reference painting; grain, palette, torn edges.
- **Content:** no modern objects, no readable text or invented signs, no watermark (one background came with a stock watermark and failed the gate), nobody extra who could be taken for family.
- **Whole figure or object:** nothing cut off by accident.

## What goes wrong most often (and the fix)

| Problem | Fix |
|---|---|
| The face changes during colouring or in a painting | New chat; the photo as the first attachment; the face rule as the first sentence of the prompt; a short written description of the face (shape, nose, ears, hairline) from the photo; compare side by side |
| Sepia or pale result for a badge | Say "full natural colour" and name skin, hair and clothes colours; reject anything brownish |
| One photoreal picture with the person and the background melted together | Ask for the background and the person separately, or for one painting with the likeness in the site style; never a photoreal scene |
| Style drifts after a few images | New chat with the reference attached; never continue in an old chat |
| Prompt from another session glued to yours | Clear the field before typing, read it back before sending |
| Wrong file moved from Downloads | Snapshot the folder before downloading; take only the new file |
| Limit reached in the middle of a batch | Write down what is left (person, prompt file, slot on the page) and stop; continue after the reset |
| Badly cut museum objects (dresses, tools) | Draw them instead: object sheet on green, then `rodopis/tools/green_key.py` |

## Who does what

- `rod-portrety` prepares crops of faces and filled-in prompts; it does not generate.
- The lead agent or `rod-web` generates in the browser, downloads and files.
- A fresh run of `rod-web` (not the one that made the images) checks the page with the images in place ([../web/quality-gate.md](../web/quality-gate.md)).
- The researcher decides on anything doubtful: is that really grandma, may this photo be coloured, may a child be shown.
