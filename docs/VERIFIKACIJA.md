# Rezultati provera

Provere su izvršene 28.12.2026. na Linux-u sa Docker-om i MiniStack-om 1.5.41.
Odnose se na lokalni emulator, ne na pravi AWS.

## Automatska provera

Komanda `bash scripts/proveri.sh` završila je sa **exit=0**:

| Provera | Rezultat |
|---|---|
| Python | 221 uspešan test |
| Node | 49 uspešnih testova |
| Playwright, računar i telefon | 80 uspešnih testova |
| DynamoDB, API, IAM konfiguracija, S3 i raspored | Sve provere uspešne |
| Trenutni ključ u fajlovima i celoj lokalnoj Git istoriji | Nije pronađen |

[Kompletna provera](../scripts/proveri.sh) može se ponoviti jednom komandom.
Izlaz se čuva lokalno u `test-results/checks/`.

[Testovi pada izvora](../tests/test_source_outage.py) proveravaju HTTP 503,
istek vremena, mrežnu grešku i neispravan JSON. Stari podaci ostaju nepromenjeni,
a log sadrži bezbednu kategoriju bez ključa.

[Provera konkurentnosti](../tests/test_optimized_checks.py) odbija pogrešnu vrednost 2
i uz Python `-OO`. Runtime provere koriste eksplicitne uslove, pa rade i kada
MiniStack postavi `PYTHONOPTIMIZE=2`.

Serverless 3.40.0 je proveren sa nezatvorenim standardnim ulazom: bez podataka
poziv je čekao najmanje 25 s; sa `--data '{}'` završio je za 3,47 s.
[Operativni testovi](../tests/test_operations.py) proveravaju otvoren ulaz,
vremensko ograničenje sa izlaznim kodom 124, prekid sa kodom 130 i ponovljeno
pokretanje bez nove instalacije nepromenjenih zavisnosti.
Pokretanje iz pseudo-terminala i sa preusmerenim izlazom bilo je uspešno.
Opcija `--odbrana` postavila je `rate(5 minutes)`; Ctrl+C prekinuo je korak sa kodom 130.

## Probe iz svežeg klona

Pre svake probe emulator je ugašen. Svaki novi klon počeo je bez instaliranih
npm paketa i podataka emulatora. Pokretanje i provera pratili su README.

| Proba | Pokretanje do pune adrese | Od kloniranja do spremnog sajta | Kompletna provera | Rezultat |
|---|---:|---:|---:|---|
| 1 | 38,35 s | 40 s | 53,74 s | 221 Python, 49 Node, 80 Playwright; exit=0 |
| 2 | 38,24 s | 41 s | 54,29 s | 221 Python, 49 Node, 80 Playwright; exit=0 |

Oba radna stabla ostala su čista. Ponovljeno pokretanje je uspelo bez ponovne
instalacije zavisnosti. Docker slike su već bile preuzete; ova vremena ne uključuju
njihovo preuzimanje na potpuno praznom računaru.

## Okruženje i paketi

Potvrđeni su Compose projekat `ev-punjaci`, mreža `ev-punjaci_default`, raspored
`rate(60 minutes)` i najviše jedno istovremeno izvršavanje sinhronizacije.
API rezultati poklapali su se sa tabelom, a S3 `app.js` sa izvornim fajlom.
Proverena je IAM konfiguracija, ne sprovođenje dozvola na pravom AWS-u.

Lambda ZIP sadrži osam fajlova iz `functions/`, bez npm paketa. Sajt sadrži četiri
sopstvena statička fajla i učitava tačno određene Leaflet i markercluster CDN resurse
uz SRI proveru integriteta.

`npm audit` je prijavio 14 razvojnih ranjivosti: 5 kritičnih, 3 visokog i 6 umerenog
nivoa. `npm audit --omit=dev` prijavio je 0. Pogođeni npm paketi nisu deo Lambda ZIP-a
ili sajta; nalaz ostaje relevantan za razvojne komande.

## Ograničenja

Za zakazani pad 27.12.2026. u 19:00:48,373 UTC sačuvan je samo
`error_type=RuntimeError`; uzrok nije potvrđen. Sledeća zakazana sinhronizacija
u 20:00:44,469 UTC uspešno je sačuvala 128 zapisa.
Dva ranija automatska uspeha na petominutnom rasporedu zabeležena su u razmaku
od 300,02 s. To ne garantuje uspeh svakog budućeg poziva.

Grad određen koordinatama je procena najbližeg referentnog sedišta do 15 km,
ne potvrda administrativne pripadnosti. Izvorni grad ostaje prikazan.

Browser testovi koriste lokalnu zamenu za OSM pločice, pa ne proveravaju dostupnost
pravih pločica. Nativni Windows i macOS nisu provereni. Provera ključa traži trenutni
ključ u lokalnim Git granama i istoriji; ne prepoznaje svaki mogući nekadašnji ključ.
