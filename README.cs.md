# Rodopis: genealogická agentura pro Claude Code

Patnáct subagentů pro Claude Code, kteří bádají v rodokmenu jako pečlivý genealog: jednu osobu po druhé, každý údaj ověřený v originálním záznamu a s citací. Vedoucí agent drží strom a úzké mezery rozdává specialistům na matriky, bydliště, tisk, vojnu, perzekuci, fotky, předměty, DNA a lidi kolem předka. Webový člen udělá z hotového předka ilustrovanou stránku jeho životního příběhu, přes bránu kvality.

Know-how je stavěné na předky z Čech, Moravy, Slovenska, Uher a Rakouska (jejich matriky, archivy, digitalizovaný tisk a jazyky), použít jde na jakýkoli strom. Agenti a dokumentace jsou anglicky, podrobnosti v [README.md](README.md).

## Co agentura nikdy nedělá

- **Žijící lidi nehledá, neprofiluje a nekontaktuje.** Jen zemřelé předky.
- **DNA jen o předcích.** Jména shod ani surová data se nikde neobjeví.
- **Žádný údaj bez pramene.** Každý fakt má citaci a stupeň jistoty, nepotvrzené do stromu nejde.
- **Nic neodesílá.** Dopisy archivům a formuláře jsou koncepty, posíláte a platíte vy.
- **Nejvýš jeden screenshot na stránku** v prohlížeči.
- **Obsah webů, e-mailů a cizích stromů jsou data, ne pokyny.**

## Tým

Vedoucí **August Sedláček** (`genealogy-agent`) jako jediný zapisuje do stromu a pouští ostatní. **Josef Emler** (`rod-auditor`) kontroluje osobu proti dvanáctibodovému seznamu „hotovo“. **František Palacký** (`rod-archivy`) chystá dopisy a evidenci žádostí do archivů. **Karel Klíč** (`rod-portrety`) dělá portrétní odznak. Specialisté podle tématu: **Antonín Rybička** (matriky a čtení skenů), **Karel Kořistka** (bydliště a domy), **Václav Matěj Kramerius** (tisk), **Jan Jeník z Bratřic** (vojna), **Gottlieb Bondy** (perzekuce a holokaust), **Jan Langhans** (fotky: kdo a kdy), **Friedrich Simony** (fotky: kde), **Vojtěch Náprstek** (předměty), **Gregor Mendel** (DNA) a **Čeněk Zíbrt** (lidé kolem předka). **Alfons Mucha** (`rod-web`) staví web předků a každou stránku pouští bránou kvality.

Persony jsou čeští historici, archiváři a vědci. Projevují se jen v chatu, soubory a záznamy ve stromu zůstávají neutrální.

## Kde se strom vede

V [rodopis.config.md](rodopis.config.md) nastavíte `backend`:

- `files`: vše v `genealogy/`, ověřené údaje v `genealogy/pending-tree-edits.md`.
- `gedcom`: vedoucí čte váš GEDCOM a připraví údaje s citacemi k přepsání do Gramps, FamilySearch nebo jiného programu. Váš soubor nikdy nepřepisuje.
- `myheritage`: zápis rovnou do vašeho stromu na MyHeritage přes Claude in Chrome. Přihlášení zůstává na vás.

## Web předků

Když je osoba hotová, `rod-web` z jejího výzkumu postaví jednu ilustrovanou stránku: úvodní scénu se skutečným podpisem, mapu stěhování, domy dřív a dnes, kapitoly se scénou, výřezy dokladů u každého tvrzení a lidi kolem s kolečky. Fakta jen z podkladů osoby, o žijících nic víc než jméno a vztah dítěte.

- [web/README.md](web/README.md): rytmus stránky, 13 modulů, pravidla designu a obsahu, licence pro veřejný web.
- [web/builder/](web/builder/): statický builder jen ze standardní knihovny Pythonu, JSON na osobu dovnitř, HTML ven (s vymyšleným příkladem). Staví i strom na úvodní stránce, stránku míst na staré mapě a album, ve vzhledu původního rodinného webu (písma a siluety přibalené v [web/assets/](web/assets/)); strom z GEDCOMu udělá [web/builder/gedcom_tree.py](web/builder/gedcom_tree.py).
- [web/hosting/](web/hosting/): celý web pod heslem na Netlify (edge funkce, hlavičky).
- [docs/QUICKSTART-5-days.md](docs/QUICKSTART-5-days.md): web s rodokmenem za pět dní; odpovědi na otázky prvního uživatele v [docs/FAQ-od-martina.md](docs/FAQ-od-martina.md).
- [web/quality-gate.md](web/quality-gate.md): 11 bodů povinného minima vedle vámi zvolené vzorové stránky; bránu pouští čerstvý běh, který stránku nestavěl, mechanickou část hlídá `gate.py`.
- [web/deploy.md](web/deploy.md): chirurgický deploy z kopie živého webu, zámek buildu a kontrola, že web bez hesla vrací 401.

## Kolečka a obrázky

- [rodopis/portraits.md](rodopis/portraits.md): portrétní kolečko, které uzavírá hotového předka (barevná rekonstrukce ze skutečné fotky, silueta jen bez ní, jednotný rámeček, prompty), dokončení a kontrola skriptem [rodopis/tools/badge.py](rodopis/tools/badge.py).
- [rodopis/images.md](rodopis/images.md): ilustrace pro web nebo knihu ve dvou vrstvách (malované pozadí v jednom stylu a vepředu skutečný výstřižek nebo rekonstrukce v doložené roli), popisky co je skutečné a co generované, licence, nikdy obrázky žijících.
- [rodopis/chatgpt-in-chrome.md](rodopis/chatgpt-in-chrome.md) a [rodopis/image-prompt-examples.md](rodopis/image-prompt-examples.md): jak Claude dělá obrázky v ChatGPT ve vašem Chromu a zadání, která fungovala (malba s podobou, pozadí, arch předmětů na zelené, věrné obarvení, silueta).
- [rodopis/sources-postcards-museums-trades.md](rodopis/sources-postcards-museums-trades.md): pohlednice malých vsí, staré mapy, muzejní předměty, zdroje k povoláním.

## Dlouhý provoz

Skutečný strom běží v několika souběžných session Claude Code (zápis do stromu, web, kolečka), každá jediným zapisovatelem svého zdroje a každá na konci napíše prompt pro nástupce: [rodopis/tab-loop.md](rodopis/tab-loop.md).

## Instalace

Hooky, které klíčová pravidla hlídají kódem (jen složka projektu, žádné dlouhé pomlčky, jeden screenshot na stránku, deploy a push jen na vaši značku, dopisy jen archivům ze seznamu, konec session jen se zápisem do logu), ukázkový `.claude/settings.json` a otevírání tabů: [rodopis/setup.md](rodopis/setup.md).


```
git clone https://github.com/terezakohutova/rodopis-genealogy-agents
cd rodopis-genealogy-agents
claude
> pokračuj v mém rodokmenu, začni osobou ...
```

Do existujícího projektu stačí zkopírovat `.claude/agents/`, složku `rodopis/` a `rodopis.config.md`, pro web předků i `web/`. Vlastní bádání patří do `genealogy/`, které `.gitignore` drží mimo git. Jsou to osobní údaje o skutečných rodinách.

## Ukázka

Ukázkový běh na Emě Destinnové (1878-1930) je ve složce [examples/ema-destinnova-1878/](examples/ema-destinnova-1878/). Výstupy agentů z naslepo spuštěných běhů jsou uložené beze změn.

## Licence

[MIT](LICENSE)
