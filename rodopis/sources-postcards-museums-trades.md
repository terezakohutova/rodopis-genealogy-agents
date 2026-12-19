# Postcards, old maps, museum objects and trades

Where the pictures of places and things on the ancestor site come from. Records of people are in [sources-matrix.md](sources-matrix.md); this file is for the illustrations. Every image keeps its source and licence in the person's image list ([images.md](images.md)). Names below are starting points; check each source's own terms of use before an image goes on a page.

## A period postcard or photo of a small village

Fastest first:

1. **Wikimedia Commons**, category of the village (Czech villages usually have one, often with old postcards in a subcategory "Old postcards of ..." or "History of ..."). Licence is on every file; public domain postcards are common.
2. **eSbírky** (esbirky.cz, the Czech portal of museum collections) and **Europeana** (europeana.eu): postcards and photos from regional museums, searchable by place name. Europeana shows the rights statement per item.
3. **The regional museum** of the district. The original site found most of its places in district and town museums; many have their own online collections or answer by e-mail. Writing to them is the researcher's job, not the agent's.
4. **Auctions and antiquarian shops** (Aukro, eBay, Delcampe and similar) by place name and "pohlednice": the quickest way to see a village around 1900. Use the listing only as a pointer or behind a password; a seller's photo is not free to publish. Watch out for twin place names (Lednice in Moravia vs Lednica in Slovakia).
5. **The village's own website or chronicle** (history page, photo gallery of the old village): often the only picture of a hamlet. Ask the municipality before publishing.

A place without any period image gets a painted background in the site style (see [image-prompt-examples.md](image-prompt-examples.md), example 2) with an honest caption, never a modern street view as the main image.

## Old maps (the "where life took them" map)

- **Third military survey, special map 1:75 000** (Spezialkarte, around 1880 to 1910): sheets are public domain scans on Wikimedia Commons. Crop the area, note its corner coordinates, and give them to the builder as `bbox`; points then land by their coordinates (`old_map` in [../web/builder/SCHEMA.md](../web/builder/SCHEMA.md)).
- **archivnimapy.cuzk.cz**: stable cadastre around 1840, house numbers and plots; the best map for "the house then".
- **mapire.eu**: the Habsburg military surveys, overlaid on today's map, good for finding coordinates of a vanished mill or farm.
- Coordinates of today's addresses: the Czech address register RÚIAN (vdp.cuzk.cz) or any map. The line between points is the order of the places, not the road they took: say so in the caption.

## Objects: "what they wore" and "what they worked with"

Order: the person's own photos first (the hat, the watch chain, the apron they wear in the picture), then documents (a military pass book, a trade licence), and only then a museum piece of the same type and period as a model for a drawing.

- **eSbírky**, **Europeana**, the **National Museum** and regional museum collections for Czech objects.
- **museum-digital** (museum-digital.org): many small Austrian and German local museums, very good for everyday tools and clothes of Central Europe around 1900.
- **Wikimedia Commons** for photos of museum objects with a free licence.
- A museum photo is a model of the shape, not an image for the page: draw the object in the site style (object sheet on green, [image-prompt-examples.md](image-prompt-examples.md), example 3) and name the model in the caption. A badly cut out museum photo looks worse than nothing.

## Trades and roles: where to look

Two kinds of sources per trade: **records of the person** (what proves they did it) and **pictures of the trade** (what it looked like). Search terms in Czech in brackets.

| Role | Records of the person | Pictures of the trade |
|---|---|---|
| Legionnaire (legionář) | legie100.com and the legionnaire database of the Military History Archive (VÚA, vuapraha.cz); casualty lists (Verlustlisten) in ANNO for the Austro-Hungarian service before | uniforms and insignia in VHU collections and on Commons; photos of legion units on Commons |
| Gendarme of the First Republic (četník) | address books, regional newspapers (transfers, commendations, incidents) in Kramerius; the gendarmerie station of the village in district archive files | the gendarmerie uniform and the station building: eSbírky, Commons (search "četnictvo", "četnická stanice") |
| Prague policeman (pražský strážník) | Prague police registration and residence records (sources-matrix), Prague address books, police press in Kramerius | photos of the Prague police around 1900 to 1930 on Commons and in eSbírky ("strážník", "policie Praha") |
| Farmer, smallholder (rolník, domkář) | land books and cadastre (house number), censuses, farmers' cooperative lists | open-air museums and agricultural museum collections (eSbírky); tools as drawings after museum pieces |
| Innkeeper (hostinský) | trade licences (živnostenské rejstříky) in district archives, address books, adverts in local papers | postcards of the inn (they were printed often), interior paintings in the site style |
| Brickworks labourer (dělník v cihelně) | censuses (occupation and workplace), accident reports and union papers in Kramerius | postcards and photos of the brickworks of the town; industrial heritage records of the building |
| Shepherd (ovčák) | censuses and parish registers (occupation of the father at a baptism) | shepherd clothes and tools in open-air museum collections; paintings and drawings of the period on Commons |

For every trade: union and trade press often printed members' news, jubilees and obituaries ([../.claude/agents/rod-tisk.md](../.claude/agents/rod-tisk.md)); the specialists `rod-vojna`, `rod-mista`, `rod-tisk` and `rod-veci` know the details.
