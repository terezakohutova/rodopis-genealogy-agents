# Otázky k webu s rodokmenem a odpovědi

Otázky položil první uživatel, který chtěl do Štědrého dne postavit rodině web podle původního: strom, mapu míst a 6 až 8 životopisů. Odpovídá autorka původního webu (s pomocí svého Clauda). Co nevíme jistě, je tak označené. Postup krok za krokem: [QUICKSTART-5-days.md](QUICKSTART-5-days.md).

## Kód

**1. Builder v repu umí stránku člověka a seznam lidí. Pošleš kód, kterým web opravdu stavíš?**
Původní web nestaví jeden čistý program. Je to přes čtyři sta skriptů srostlých s našimi daty (jeden skript na osobu, sdílené moduly, desítky jednorázových oprav), plné jmen, cest a čísel z našeho stromu, takže ho zveřejnit nejde. Do repa jsem proto přenesla to, co z něj stojí za převzetí, v čisté podobě: builder teď kromě stránek osob staví **strom na úvodní stránce**, **stránku míst na staré mapě** a **album**, kreslí **mapy „Kudy chodil“** a dává siluety lidem bez fotky. Vše v [../web/builder/](../web/builder/), formát dat v [../web/builder/SCHEMA.md](../web/builder/SCHEMA.md), ukázka s vymyšlenou rodinou: `python web/builder/build.py web/builder/example out/`.

**2. Můžeme převzít vzhled, tedy rozložení, barvy a písma?**
Ano. Výchozí vzhled builderu je teď ten náš: tmavé hnědé pozadí s rezavým proužkem a „sluncem“, krémové papírové karty, úzké verzálky Archivo, text EB Garamond, kolečka v oranžovém prstenci, rezavá tlačítka. Písma jsou v repu (licence SIL OFL), takže nepotřebujete žádné CDN. Pro soukromý rodinný web klidně.

**3. Odkud bere strom na úvodní stránce data?**
U nás je zapsaný ručně v builderu z našich podkladů o každé osobě a z přepisu pohledu „předci“ na MyHeritage, kolečka (profilovky) jsou stažená z MyHeritage. Pro vás je jednodušší cesta: exportujte GEDCOM z MyHeritage a pusťte `python -I web/builder/gedcom_tree.py strom.ged @I1@ --generations 4`. Vypíše blok `tree` do `site.json`, jen zemřelé předky (žijící vynechá). Pak ho projděte ručně.

**4. Jak děláš mapy v životopisech, třeba „Kudy chodil“? Odkud máš staré mapy a jak na ně dáváš body?**
Podklad je výřez listu speciální mapy 1:75 000 z doby kolem roku 1900 (třetí vojenské mapování, volné dílo na Wikimedia Commons). U výřezu si zapíšu souřadnice rohů, body míst mají souřadnice dnešních adres (RÚIAN) a skript je na mapu přepočítá, očísluje, spojí přerušovanou čarou v pořadí života a přidá měřítko. Čára je pořadí míst, ne skutečná cesta, a tak to stojí i v popisku. V repu to dělá `old_map` (u osoby `map.old_map`, pro všechna místa `places_map`). Stránka všech míst u nás používá Leaflet bez cizích dlaždic, v repu je statická stará mapa, která funguje i bez JavaScriptu. Další mapy: archivnimapy.cuzk.cz (stabilní katastr kolem 1840, čísla domů), mapire.eu.

## Obrázky z ChatGPT

**5. Jaký máš tarif a kolik obrázků denně ti projde?**
ChatGPT Plus. Přesný denní počet nevím. Z deníku: jeden večer prošlo 28 koleček za zhruba 70 minut a pak přišel limit; obnova byla vždy zhruba po třech hodinách. Počítejte tedy s několika desítkami obrázků na jeden zátah a pak s pauzou. Při limitu jsem malby výjimečně dělala v Gemini, ale vypadají jinak a musí projít stejnou kontrolou.

**6. Kolik pokusů průměrně na jeden dobrý obrázek?**
Průměr jsem neměřila. Siluety a kolečka většinou vyjdou napoprvé. Malby s podobou člověka obvykle na první nebo druhý pokus, ale když tvář ujede, dělá se znovu v novém chatu, a u některých to trvalo víc kol.

**7. Zadává obrázky Claude sám přes Chrome, nebo ručně? Co se nejčastěji pokazí?**
Claude sám v mém Chromu, já jen hlídám limit a výsledek. Nejčastěji: tvář ujede (zmladí, uhladí, změní nos), obarvení vyjde do sépie místo plných barev, scéna vyjde fotorealisticky slitá do jednoho obrázku (pozadí rozmazané, postava useknutá), styl se po pár obrázcích v jednom chatu posune, a při víc záložkách v jednom Chromu se slepí cizí rozepsaný prompt nebo se splete stažený soubor. Proto: každý obrázek nový chat, před psaním vyčistit pole, stažený soubor brát jen ten, který opravdu přibyl. Celé v [../rodopis/chatgpt-in-chrome.md](../rodopis/chatgpt-in-chrome.md).

**8. Pošleš obrázek, který přikládáš jako vzor stylu, a dvě tři zadání, která se povedla?**
Ano: [../web/assets/style-reference/painted-scene.jpg](../web/assets/style-reference/painted-scene.jpg) (malovaná scéna bez rozpoznatelných lidí) a [../web/assets/style-reference/objects-sheet-green.jpg](../web/assets/style-reference/objects-sheet-green.jpg) (kreslené oblečení na zelené). Zadání pro malovanou scénu na začátek stránky, pozadí a kreslené oblečení nebo nářadí jsou v [../rodopis/image-prompt-examples.md](../rodopis/image-prompt-examples.md); jsou to naše skutečná zadání, jen s vymyšlenými lidmi. Oblečení a nářadí se generuje na čistou zelenou a `rodopis/tools/green_key.py` ho rozřeže na průhledné PNG.

**9. Co nejvíc pomáhá, aby při obarvení staré fotky nezměnil tvář?**
Nový chat pro každou fotku, originál jako první příloha a hned první věta zadání „keep every face exactly as it is, do not retouch or beautify“. Nic nepřidávat, neměnit ořez. U maleb s podobou pomáhá krátký popis tváře z fotky (tvar obličeje, nos, uši, vlasy) a věta „do not beautify or smooth it“. Výsledek vždycky porovnat vedle originálu; když se tvář jen trochu změnila, nepoužít a udělat znovu. Zadání: [../rodopis/image-prompt-examples.md](../rodopis/image-prompt-examples.md), příklad 4.

**10. Můžeme použít tvoje obecné siluety muže, ženy a dítěte?**
Ano, jsou v [../web/assets/silhouettes/](../web/assets/silhouettes/) (muž, žena, chlapec, dívka, miminko), bez podpisu a bez osobních údajů. V datech stačí `"src": "silhouette:man"`; strom je dává sám každému bez kolečka.

## Pohlednice, muzea a řemesla

**11. Kde nejrychleji najdeš starou pohlednici nebo fotku malé vesnice?**
Wikimedia Commons (kategorie obce), eSbírky a Europeana, okresní muzeum, aukce a antikvariáty podle jména obce (jen jako vodítko, fotka prodejce se nesmí volně zveřejnit), web nebo kronika obce. Pozor na stejná jména obcí. Podrobně: [../rodopis/sources-postcards-museums-trades.md](../rodopis/sources-postcards-museums-trades.md).

**12. Kde hledáš předlohy pro „Co nosil“ a „Čím pracoval“?**
Nejdřív na jeho vlastních fotkách (klobouk ze svatby, řetízek od hodinek). Pak kus stejného typu a doby ve sbírkách: eSbírky, Národní muzeum, regionální muzea, museum-digital (malá rakouská a německá muzea, výborná na nářadí a oblečení kolem roku 1900), Commons. Muzejní fotka je jen předloha tvaru, na stránku jde kresba ve stylu webu s předlohou v popisku.

**13. Zdroje k povoláním: četník, legionář, pražský strážník, rolník, hostinský, dělník v cihelně, ovčák?**
Tabulka v [../rodopis/sources-postcards-museums-trades.md](../rodopis/sources-postcards-museums-trades.md). Jisté z naší práce: legionáři legie100.com a databáze VÚA (vuapraha.cz), rakousko-uherská služba ve ztrátových listinách (Verlustlisten) v ANNO, Praha v policejních přihláškách a adresářích, živnosti v živnostenských rejstřících a adresářích, všechno ostatní v dobovém a odborovém tisku v Krameriovi. U četníků, ovčáků a cihlářů jsou v tabulce místa, kde začít; konkrétní sbírky jsem pro ně nehledala.

## Jak na tom pracuju

**14. Jak vypadá práce na jedné stránce od začátku do konce a jak dlouho trvá?**
(1) Vedoucí agent sesbírá a ověří fakta o osobě, specialisté (matriky, místa, tisk, vojsko) doplní, co chybí. (2) Auditor zkontroluje podklady. (3) Webový agent napíše kapitoly jen z podkladů a postaví stránku. (4) Obrázky v ChatGPT. (5) Brána: jiný, čerstvý běh webového agenta stránku porovná vedle nejlepší hotové stránky na šířce počítače i mobilu, a když neprojde, vrací seznam oprav. (6) Já se podívám, pak nasazení. Jak dlouho jedna stránka trvá, jsem neměřila; vždycky to byla víc kol brány. Přesný čas doplní autorka.

**15. Co Claude nejčastěji pokazí?**
Věty typu „nevíme“ a historie hledání místo příběhu; fakta nad rámec podkladů; stejná fotka na stránce několikrát; useknuté tváře a podpisy; mapa nebo Street View jako hlavní obrázek; smrt dřív než „Co nosil“; fotorealistické scény; vodoznak na stažené předloze; knihovna z cizího CDN, která na živém webu s bezpečnostními hlavičkami nejede; a nasazení stránky, která ještě neměla jít ven. Většinu z toho teď chytí `gate.py`, zbytek kontrola okem.

**16. Píše text i skládá stránku jeden agent, nebo to máš rozdělené?**
Rozdělené. Fakta dodává vedoucí agent se specialisty, text i stavbu stránky dělá webový agent (`rod-web`) jen z ověřených podkladů, kolečka připravuje `rod-portrety` a bránu vždycky pouští jiný běh `rod-web`, než který stránku stavěl, protože vlastní práci nikdo nezkontroluje dobře.

**17. Kdybys měla jen pět dní, co bys udělala první a co bys vynechala?**
První: strom (z GEDCOMu za hodinu), výběr 6 až 8 lidí s fotkami a doklady, u každého hlavičková malba s podobou a kapitoly s výřezy dokladů, stránka míst. Vynechala bych: série obrázků, scrollytelling, víc rekonstrukcí v různých pózách, „Co nosil“, album po desetiletích. Radši méně obrázků než vymyšlená fakta nebo změněná tvář. Plán po dnech: [QUICKSTART-5-days.md](QUICKSTART-5-days.md).

## Hotový web

**18. Jak máš udělané heslo a stačí na to Netlify zdarma?**
Celý web hlídá Netlify Edge Function s HTTP Basic Auth: prohlížeč se jednou zeptá na jméno a heslo, hlídá se každá cesta včetně obrázků. Jméno a heslo jsou jen v proměnných prostředí Netlify, nikdy v souborech; bez nich web nepustí nikoho. Po každém nasazení kontrola, že web bez hesla vrací 401. Kód a návod: [../web/hosting/](../web/hosting/) a [../web/deploy.md](../web/deploy.md). My máme placený tarif, protože na jednom účtu nasazujeme víc webů mnohokrát denně a každé nasazení stojí kredity. Pro rodinný web s pár nasazeními by zdarma stačit mohlo, ale jistě to nevím: zkontrolujte aktuální ceník Netlify a zda bezplatný tarif zahrnuje Edge Functions.

**19. Jak si s webem a heslem poradili starší příbuzní? Mobil, nebo počítač?**
Zatím nevím, doplní autorka. Web je stavěný a kontrolovaný na obou šířkách (počítač 1366 px, mobil 390 px). Doporučení: heslo poslat zvlášť od odkazu a prohlížeč ho pak už pamatuje.
