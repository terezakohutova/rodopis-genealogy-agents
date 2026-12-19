# MyHeritage: field notes

Traps and shortcuts collected over many months of daily work in MyHeritage through Claude in Chrome. They extend [myheritage.md](myheritage.md); the section names match. All of it uses the normal browser tools (rule 33: no scripts against the site).

## Chrome window and tab health

- A background tab of a shared window can stop reacting: screenshots time out, clicks do nothing. Work in one tab at the front and navigate it instead of switching. A tab that reports 0 x 0 is replaced with a new one, not retried.
- `tabs_close_mcp` inside a `browser_batch` breaks the rest of the batch. Close tabs in a separate call.
- When `find` fails on a rate limit (429), `read_page filter=interactive` still returns refs.
- After navigating to a profile, wait about 3 s before `get_page_text`; earlier it returns "No text content".

## Navigation

- **Record pages:** `research/record-<collectionID>-<itemID>/` with the trailing slash (without it the page "does not exist"). Older record URLs redirect to a search, so cite the short form. The Sources tab shows shortened URLs; read the real link with `read_page ref_id`.
- **Pedigree view:** `pedigree-tree-<site>-<personID>/<slug>?familyTreeID=1` with `get_page_text` lists names and years for four generations. In the ancestor view, photos are not drawn from the 4th generation on: a badge missing there is not an upload error.
- **One person's media without opening photos:** `photo-world/<site>?tree_id=1&individual_id=<personID>`, wait 3 s, `get_page_text`; it ends with the media count and the file names.
- **A photo link opens a new tab:** read its URL from the tab context, close the new tab, navigate the original tab there.
- **Full resolution of your own photos:** the photo page's own download or full size view; for record scans, cite the record and crop what the viewer shows.
- **New IDs are not sequential:** other sessions add people and photos in between. Read a new person's ID from the URL; never guess it.

## Built in tools worth using

- **Consistency Checker clicks are not always saved.** A row disappears and the counter drops in the browser, but many actions never reach the server. Click in batches of 5 to 10, reload, count again (rule 36).
- **Bulk name audit:** Manage trees, Export to GEDCOM without photos; the link arrives by e-mail. Use it as a list of the whole tree (surname forms, married names), and diff a second export after corrections. GEDCOM IDs map to site person IDs by a fixed offset; confirm it on one person.
- **Duplicate check before adding a person:** on any photo page click "Tag another person" and type the first letters; suggestions show years, "No results" means not in the tree. Clear the field and leave without choosing.

## Recipe: event, citation, crop (more)

- **Witnesses of a shared marriage get wiped.** The second spouse's facts editor, the quick editor, or saving general citations right after creating the marriage can load the Witnesses field empty and clear it on both cards. On any card with a marriage, `find` the field before saving and refill it; check the profile after. For a widow's second marriage, cite on the new husband's card.
- **Confidence type-ahead leaks into the URL field.** Typing into the confidence select can drop a letter into the last text field. Set confidence first (or with `form_input`), then check the URL with `zoom`.
- **A wrong source name is expensive:** `form_input` with a name that does not match exactly dumps the whole option list into context. Copy the exact name first, diacritics included.
- **Hidden template select:** a `find` hit "<Select source>" can belong to a hidden template panel; the citation is then dropped on save. Use the visible select of the new panel and check that the event shows "one citation source".
- **The last "Add citation source" link is usually the wrong one** (it belongs to the empty template below). Click the link under the right panel heading.
- **OK in the new fact dialog changes every ref:** `find` again before "Save and close".
- **"+ Add new source" can clear the panel:** create the source first, then type, then select.
- **Date qualifiers:** for "to <year>" type the year as "Exact" first, then switch. "Between X and X" with the same year can freeze the card; use "Exact".
- **Two Marriage events from an imported tree:** move the data into the family event (the one with the spouse) and remove the personal one.
- **An event citation that will not save:** add a general citation starting "BELONGS TO EVENT: <event, date>".
- **Quick editor** ("Edit profile" dialog) sets birth, death, maiden name, living or deceased and the marriage without the facts page. Escape closes without saving.
- **Crop for a person without an event:** profile, Photos, "Add photos of <person>", wait for "Uploaded 1/1", then Finish. Without the check, uploads were lost silently.

## Heavy cards (more)

- **Scrolling:** several `scroll` calls at the maximum amount, or drag the scrollbar thumb. End and Page Up often do nothing until every editor has loaded.
- **A card that silently drops every change** after "Save and close": do not use its facts page again; use profile events, general citations or a biography note.

## People and relationships

- **Adding a mother when the father exists:** "Add mother" can open the father's profile. Use "Add partner" on the father; the child joins the couple.
- **"Add partner" side effects:** it attaches an existing child without a second parent to the new partner without asking, and gives the woman the husband's surname in the masculine form; fix the married name.
- **New relatives start as Living:** switch to Deceased in the dialog before filling anything.
- **Moving a child to another wife of the same father:** on the child, Remove connection from parents; on the right mother, More, Connect existing person, "to child".
- **A child with only its mother:** remove the child from the couple; on the mother add a temporary child with "no father (single mother family)"; connect the real child to that family; delete the temporary card.
- **Second parent:** while one parent exists, "Connect existing person, to parent" offers only an adoptive parent. Go through the first parent's partner, or use "Add father".
- **Replacing a profile photo:** if a photo is already the profile photo, a new upload is ignored. "Remove profile photo" first (it stays in the gallery), upload, wait for the zoom slider, OK, then verify on the photo page ("Current") or reload and `zoom` the header.
- **Automatic profile photos:** for a person without one, "Add photos of <person>" or tagging makes that image the profile photo. If it is a document crop, remove it as profile photo.
- **Photo IDs:** each profile photo upload uses two IDs and other sessions upload in between. Check the file name on the photo page before writing a caption.

## Photo pages

- **Caption:** photo page, Details, Notes "Add" (the "Add" at the top does not save), `form_input` into the textarea, Apply. `ctrl+a` in that textarea types "a".
- **Title:** click the heading, select all, type, Save (Return does not save). About 100 characters at most. The first year in the title becomes the photo date; correct the date field.
- **Tagging:** click the face first, then type the name (maiden surname finds best), pick the suggestion, "Tagging done". Typing before clicking leaves the box in the corner: remove and redo.
- **Rich text editor:** Find and Replace replaces nothing until "Find" was clicked once.

## Smart Matches and Record Matches

- **List filters:** `matches-by-people?matchType=<1 all, 2 Smart, 4 Record>&matchStatus=<32 pending, 64 new, 16 rejected, 256 ignored>&sortBy=32`.
- **The list is not paginated:** the next 20 people load after `scroll_to` on the last card. A "Find person" search stays active for the tab; close it afterwards.
- **Built in bulk buttons, in this order** (rule 37): confirm a person's certain matches one by one, then the platform's own "Reject all". Never "Confirm all". "Ignore this person" only for people labelled as related by marriage. Test on one person, counting before and after.
- **Work a person's list from the bottom:** the refs of the links above stay valid when the lowest one disappears.
- **"Print" trap:** on a Record Match page "Print" sits next to reject; the print dialog freezes the tab. Navigate away.
- **Deciding:** `get_page_text` on the compare page shows both families, enough to decide. A wrong confirmation is undone there with "Undo confirmation". When a person's match page does not exist, the profile's "Matches" tab lists them.

## Record collections on MyHeritage

- **Census indexes mislead:** the "house number" can be the entry order (the real one is in the sheet header), names and dates are often wrong, the residence can be the district. Read the scan.
- The viewer arrows on a census sheet lead to neighbouring households or to the cover with street and house number.

## Uploading files

- Upload from a folder that no cloud sync touches: a synced folder can give files a second hard link that breaks the upload.
- Images of 3 MB and more can freeze the renderer; reduce them to about 1000 to 1600 px first.

## Rate limits and errors

- **Daily limits are per account, across all sessions** (rule 38). Two or three sessions writing to the tree at most. After the limit message every writing session stops; the last edit counts as unverified.
- Dozens of quick page loads trigger 429 as well.
