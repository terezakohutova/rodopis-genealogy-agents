# Archive letter skeleton

rod-archivy fills this in per addressee, one letter for all gaps aimed at the same institution. Values in angle brackets come from the brief, the person's `status.md` and the archive register; nothing is guessed. Saved as `genealogy/archives/letters/<YYYY-MM-DD>-<institution-slug>.md` (or a Gmail draft when `gmail_drafts: on`). The researcher reviews and sends.

## File layout

```
To: <verified address> (source: <register row / official website URL>)
Subject: <request type>: <surname>, <place>, <years>

<letter body>

---
Request log rows: <#, #>
Checked against the register: does not hold <...>, how to apply <...>
```

## Body, English

```
Dear Sir or Madam,

I am researching my own family history and would like to ask for your help with the following records.

Person: <full name> (also recorded as <variants>), born <date> in <place>, house no. <n>, son/daughter of <parents>.
What we already know: <fact> (<source, reference, image>).
What I am asking for: <record type> in <fonds / register>, years <from to>, place <place>.

If you hold these records, could you please let me know the fee and how to pay? A scan or copy of the whole entry would be ideal.
If the records are held elsewhere, I would be grateful for a pointer.

Thank you very much for your work and your time.

Kind regards,
<researcher name and contact as given by the researcher>
```

## Body, Czech

```
Dobrý den,

zpracovávám vlastní rodokmen a chtěl(a) bych Vás poprosit o pomoc s následujícími záznamy.

Osoba: <celé jméno> (zapisováno také jako <varianty>), narozen(a) <datum> v <místo>, čp. <n>, syn/dcera <rodiče>.
Co už víme: <fakt> (<pramen, signatura, snímek>).
Oč žádám: <typ záznamu> ve fondu <fond / matrika>, roky <od do>, obec <obec>.

Pokud záznamy máte, mohl(a) bych poprosit o informaci o poplatku a způsobu platby? Ideální by byl sken nebo kopie celého zápisu.
Pokud jsou záznamy uloženy jinde, budu vděčný/vděčná za nasměrování.

Děkuji za Vaši práci a čas.

S pozdravem
<jméno a kontakt badatele, jak je zadal>
```

## Checks before the letter is final

- The institution takes e-mail or letters (not a form only).
- The register does not list these records as "does not hold".
- No request for the same thing is already running.
- Every name variant is listed.
- Every known fact has its source; no guess is written as a fact.
- The address is verified.
- The letter uses the channel the register records for this institution and does not ask which channel they prefer (`rodopis/rules.md` section 31).
- It asks for a scan by e-mail or a download link, not a paper copy, unless the register says otherwise.
- Web addresses are written in full with `https://`. Some mail clients turn a bare domain in a draft into a redirect link.

## Reply to an institution

When an archive answers, rod-archivy drafts the reply by `rodopis/rules.md` section 32:

```
Dear <name or Sir or Madam>,

thank you very much for <what exactly they did or sent>.

<their question 1>: <answer, or: the researcher will send it>
<their question 2>: <answer>

<only if they offered copies for a fee within the researcher's limit:>
We gladly accept the fee of <amount>. Could you please send the copy by e-mail and let us know the payment details?

Thank you again for your help.

Kind regards,
<researcher name and contact as given by the researcher>
```

- Every question and request in their message has a line; none is skipped.
- After a result or a negative, this thank-you closes the thread and the request row becomes "closed, thanked".

## Registry office request (data box or letter), Czech

```
Věc: Žádost o <doslovný výpis / fotokopii zápisu> o <narození / sňatku / úmrtí>, <jméno a příjmení>, <datum>

Dobrý den,

žádám o vydání <druh dokladu> z matriční knihy <narozených / oddaných / zemřelých>:

Jméno a příjmení: <celé jméno, u ženy i rodné příjmení>
Narozen(a): <datum, místo>
<Zemřel(a) / Sňatek>: <datum, místo>

Žadatel(ka): <jméno badatele>, <vztah, např. pravnučka, přímá linie>
Účel: rodinná historie (rodokmen)

<jen když úřad chce platbu předem:> Správní poplatek <částka> jsem uhradil(a) na účet <účet>, VS <symbol>. Potvrzení o platbě přikládám.
<jinak:> Poplatek uhradím podle Vašich pokynů.

Doklad prosím zašlete <do datové schránky / na adresu: adresa, jak ji badatel zadal>.

Děkuji za vyřízení.

S pozdravem
<jméno badatele>

Příloha: <potvrzení o platbě, pokud se platí předem>
```

Before it is final: the record is still inside the protection period (so it belongs to this office), the relationship is stated, the data box ID comes from the official list, payment is claimed only when confirmed.
