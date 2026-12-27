# Zahtevi projekta i verifikacija

Autoritet je [originalni PDF](../projekat.pdf), pročitan u celini, uključujući odeljke 2, 3, 7 i 8.
Provere se odnose na lokalni MiniStack, ne na pravi AWS. „Ispunjeno“ zahteva izvršen dokaz.
[Zapis završne provere](VERIFIKACIJA.md) povezuje sačuvane izlaze i komande.

| PDF | Zahtev | Gde je realizovan | Dokaz | Status |
|---|---|---|---|---|
| 1 | Web aplikacija sa interaktivnom mapom punjača Srbije i osnovnim podacima | `web/`, `functions/`, `serverless.yml` | Stvarni API i Playwright `real-flow.spec.js` | Ispunjeno |
| 2 | Svi minimalni zahtevi moraju biti ispunjeni | Sledeći redovi ove tabele | Završna objedinjena provera | Provera je obavezna |
| 2, ažurnost | Aplikacija sama periodično preuzima najnovije OCM podatke i čuva ih | EventBridge → `sync_chargers.py` → DynamoDB | Dva ranije zabeležena automatska uspeha na 300,02 s; sadašnji raspored i keš proverava `check-sync-runtime.py` | Ispunjeno na emulatoru |
| 2, keš | Otvaranje stranice ne čeka OCM preuzimanje | `get_chargers.py`, `web/app.js` | Unit reader-never-requests-OCM i zabrana OCM API poziva u browser testovima | Ispunjeno |
| 2, pretraga | Na vrhu su polje grada i dugme | `web/index.html`, `style.css` | `layout.spec.js`, oba viewport-a | Ispunjeno |
| 2, rezultat | Posle pretrage samo punjači izabranog grada | Query `TownIndex`, `app.js` | `real-flow.spec.js`, `check-api-runtime.py` poređenje ID-jeva | Ispunjeno za kanonski grad |
| 2, unos | Nezavisnost od velikih slova | `towns.py:normalize_town` | `test_towns.py`, `pdf-contract.spec.js` | Ispunjeno |
| 2, unos | Nezavisnost od viška razmaka | Ista normalizacija pri upisu i čitanju | Isti unit i stvarni browser slučajevi | Ispunjeno |
| 2, unos | Latinica i ćirilica | `towns.py` | Testovi oba pisma i API poređenje | Ispunjeno |
| 2, kvalitet | Uvažiti neuređene korisničke OCM podatke | `charger_data.py`, zaštite u sync-u | Testovi null/ID/koordinata/duplikata; `test_source_outage.py` | Ispunjeno za testirane slučajeve; izvor nije garantovano tačan |
| 2, mapa | Markeri na mapi Srbije | Leaflet u `app.js` | `real-flow.spec.js`, `clusters.spec.js` | Ispunjeno |
| 2, popup | Klik na marker otvara osnovne informacije | `charger-view.js:popupFor` | Stvarni klik i poređenje sa API poljima | Ispunjeno |
| 2, popup | Naziv | `popupFor`, bezbedan DOM | Stvarni i kontrolisani popup test | Ispunjeno |
| 2, popup | Adresa | Isto | Isto | Ispunjeno |
| 2, popup | Grad i poštanski broj | Izvorni grad, posebno kanonski/procenjeni grad | Stvarni/controlled testovi | Ispunjeno |
| 2, popup | Broj priključaka | Potpun zbir Quantity; mesta odvojeno | `test_charger_data.py`, popup test | Ispunjeno; način računanja potvrđen od autora |
| 2, popup | Verifikovanost | true→Da, false→Ne, nedostaje→N/A | Node i controlled browser test | Ispunjeno |
| 2, popup | ID | `chargerId` | API/marker/popup poređenje | Ispunjeno |
| 2, nedostajuće | Jasna oznaka, npr. N/A, umesto praznog polja | `valueLabel`, `verificationLabel` | Node i controlled testovi za nedostajuće/0/false | Ispunjeno |
| 2, brojač | Vidljiv broj trenutno prikazanih punjača | `countMessage`, `#result-count` | Node i dinamički API/browser testovi | Ispunjeno |
| 2, izvor | OCM atribucija i link u dnu | `footer` | Footer/layout testovi, oba viewport-a | Ispunjeno |
| 3 | Lokalno okruženje sa vežbi | MiniStack 1.5.41, StackDeck, Serverless v3 | Stvarni deploy i runtime probe | Ispunjeno |
| 3 | Automatizovano postavljanje cele aplikacije i stranice | `bash pokreni.sh` | Objedinjeni start i dve završne probe iz svežeg klona | Ispunjeno — dve probe iz novog klona, oba exit=0 |
| 3 | README sa koracima pokretanja | `README.md` | Dva nova foldera prate samo README | Ispunjeno — dve probe iz novog klona, oba exit=0 |
| 3 | Besplatan lični OCM ključ preko registracije | Autor lokalno pravi svoj ključ i `.env` | Autorova prijava; stvarni autorizovani uvoz | Ispunjeno po prijavi autora i izvršenom uvozu; registracija nije automatizovana |
| 3 | Ključ ne sme u kod/repozitorijum | `.gitignore`, `check-no-secrets.sh` | Provera trenutnog ključa u radnim/staged fajlovima i celoj lokalnoj Git istoriji | Ispunjeno u izvršenoj proveri |
| 4 | Polazna struktura je predlog i sme se menjati | Zadržan osnovni raspored, Compose projekat `ev-punjaci` | PDF ne propisuje ime kontejnera | Dozvola, ne dodatni zahtev |
| 5 | Preporuka bar dva proširenja po izboru, ili novih | Bolji grad, Cela Srbija, grupisanje, detalji | Unit/API i 80 browser testova | Ispunjena preporuka sa četiri proširenja |
| 5, bolji grad | Koordinate kada tekst nedostaje/nepouzdan je | `towns.py:resolve_town`, statička atribuirana referenca | Town/converter testovi; popup oznaka procene | Ispunjeno uz ograničenje 15 km i bez garancije opštine |
| 5, grupe | Grupa sa brojem, razdvaja se pri uvećanju | markercluster 1.5.3 | `clusters.spec.js`, kontrolisana 3 ID na istim koordinatama | Ispunjeno |
| 5, svi | Cela Srbija i opravdan izbor operacije | Paginiran Scan malog nacionalnog keša | `test_all_chargers.py`, `all-serbia.spec.js`, Scan/API ID poređenje | Ispunjeno |
| 5, detalji | Više podataka na osnovu ID-ja sa servera | `get_charger.py`, dijalog | GetItem, 200/400/404, `details.spec.js` | Ispunjeno |
| 5, ostale ideje | Boje, blizina, ručno osvežavanje, filteri, lista gradova | Nisu izabrani | PDF ih predlaže kao izbore, ne sve obavezno | Nije obavezno |
| 6 | Preporuka korišćenja cloud servisa gde ima smisla | Lambda, DynamoDB, EventBridge, API Gateway, S3 | Deploy i runtime konfiguracija | Ispunjeno na lokalnom emulatoru |
| 7 | Mejl predavačima do 30.12.2026. u 12h | Obaveza autora | Mejl nije poslat u okviru ovog rada | Ostaje Petru |
| 7 | Mejl sadrži link repozitorijuma | `https://github.com/petronije19/ev-punjaci` | Repozitorijum postoji; pristup predavača nije potvrđen | Ostaje Petru |
| 7 | Mejl navodi samostalni rad ili oba imena | Petar Popović, samostalno | Izjava autora; pripremljen tekst u README-u | Slanje ostaje Petru |
| 7 | Izmene dozvoljene do početka odbrane | Pravilo PDF-a | Nije funkcija softvera | Važeće pravilo |
| 8 | Usmena odbrana na fakultetu 30.12; vreme/učionica naknadno | Autor proverava obaveštenje | Nije održana; tačno vreme/učionica nisu potvrđeni | Ostaje Petru |
| 8 | Sopstveni računar i pokretanje od početka | README i dve generalne probe | Tehničke probe ne zamenjuju stvarnu odbranu | Dve tehničke probe ispunjene; stvarna odbrana ostaje Petru |
| 8 | Za rad u paru oba studenta prisutna | Samostalan projekat | Izjava autora | Nije primenljivo |
