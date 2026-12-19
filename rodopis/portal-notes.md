# Portal notes

How the archive and database portals of [sources-matrix.md](sources-matrix.md) actually behave, verified in use. Check a portal here before opening it (rule 39). Respect every portal's terms: where a portal forbids automated access or shows a human check, the researcher browses and the agent prepares the exact list (book, year, image). Go slowly everywhere; fast clicking gets the researcher blocked.

## Czech regional archives

- **ARON (State Regional Archive Zámrsk):** a JSON API at `/api/aron/apu/<id>`; among the digital object files take `type == PUBLISHED`, `order` is the image number, the image is `/api/aron/referencedfiles/<fileId>` (about 5500 x 4400 px). `/related/under` returns at most 100 children; the whole subtree is `/api/aron/apu/<id>/tree`. Filial villages appear in the descriptions of the mother parish's books.
- **eBadatelna (State Regional Archive Prague):** a scan opens at `/d/<registerID>/<image>`; the header shows the years of births, marriages, deaths and their indexes ("---" = no index). Images are tied to the session. A search by locality lists every book of a place, civil registers too; pick the place with its district. Index columns can be shifted by one row, and "Page" in an index is the page, not the image number. A Tomcat default page means an outage.
- **digi.soalitomerice.cz (Litoměřice):** change the image number in the viewer's select and go slowly, image by image (fast changes bring a 30 minute ban). Filled search fields persist and silently filter later searches; clear them. Detail URLs are not permanent: cite the digital set and the image number.
- **Porta fontium (Plzeň):** the image server returns a crop directly: `fcgi-bin/iipsrv.fcgi?FIF=<image path>&RGN=x,y,w,h&WID=2400&CVT=jpeg` (RGN as fractions from 0 to 1); image paths are listed on the book page.
- **DigiArchiv (Třeboň):** zoom and position through the URL `/<bookID>/<image>/<x>/<y>/<zoom %>/0` (about 25 % shows a double page). Some books have an "Index | Notes of users" panel with names per image: check it before browsing blind. About 10 fast navigations bring "Web protection": wait.
- **digi.archives.cz (Opava):** a bot check before every search and automated browsing is forbidden: the researcher browses. Never invent URLs; start from a permalink (matriky.online).

## National and city archives

- **National Archives digital reading room and VadeMeCum:** open the permalink, choose the page in the page select (the `scan` parameter does not work).
- **Prague City Archives:** `...permalink?xid=<xid>&scan=<N>` opens the image; indexes of civil books are at the end of the book.

## Other countries and big portals

- **Slovakiana census sheets 1930 and 1940:** search by municipality (`wcm.slovakiana.sk/censussheet/search?...searchText=<place>`); names are not indexed and the 1940 sheets are blacked out. Read the district overview sheet first (house numbers, owners, persons), then the house sheet. IIIF images, region crops work.
- **FamilySearch image viewer:** the Image Index panel lists names per image; jump by image number and `find` the name to search a book without downloading. Volume group names can be wrong: check the residence in the entry.
- **Kramerius (CDK and library instances):** check the licence first (some titles only on a library terminal). The search API returns OCR snippets; public pages give the full image through IIIF and word coordinates through ALTO, for exact crops. If one library denies full quality, try another library's copy of the title.
- **Czech archival maps:** `ags.cuzk.cz/archiv`. Indication sketches show owners' house numbers (small, black) and parcels (red). For today's address and coordinates, the RÚIAN geocoder accepts "town + house number".

## Victim and military databases

- **Terezín Memorial:** person pages and card scans load without login. **holocaust.cz:** searches by surname only and keeps old form values; clear them. **DÖW:** a birth date alone works. **IKG Vienna cemetery database:** search by group, row and grave to see the whole family grave. **Arolsen:** a public JSON API lists files and image URLs; one image at a time.
- **Military Archives (legionaries, the fallen):** choose the database in the select, fill in the surname, use the form's own search button.

## Image portals

- **eSbírky:** image URLs can serve WebP under a .jpg name; ask for `Accept: image/jpeg`.
- **Wikimedia Commons API:** about 5 fast queries give 429; use one `imageinfo` call with `iiurlwidth`.
- **"I'm not a robot" checks** (some newspaper archives): the researcher only.
