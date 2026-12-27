# Zapis završnih provera

Provere izvršene 28.12.2026. na lokalnom Linux/Docker okruženju, MiniStack 1.5.41.
Autor projekta: Petar Popović. Ovo su izvršene tehničke provere uz pomoć alata;
ne predstavljaju održanu usmenu odbranu niti izmišljene samostalne odgovore autora.

## Automatska provera

`bash scripts/proveri.sh` u osnovnom folderu: **221 Python, 49 Node, 80 Playwright**,
oba browser projekta (računar i telefon), sve runtime probe i provera ključa, **exit=0**.
Sačuvan kompletan izlaz: `test-results/checks/2026-12-28-003221-536635741.txt`.
Dijagnostički fajlovi su lokalni i ignorisani; komanda pravi nov dokaz pri svakom izvršavanju.

Python uključuje testove za HTTP503, timeout, mrežnu grešku i neispravan JSON:
stari podaci ostaju nepromenjeni, nema Scan/upisa i u logu je samo bezbedna kategorija.
Runtime probe koriste eksplicitne uslove i rade i uz MiniStack `PYTHONOPTIMIZE=2`.
Poseban test dokazuje da pogrešan concurrency2 izaziva grešku i uz `-OO`.

Regresija otvorenog standardnog ulaza proverena je i stvarnim Serverless3.40.0:
bez payload-a nezatvorena cev čeka najmanje25s, sa `--data '{}'` završava za3,47s.
Dodatni testovi proveravaju tačno jedan payload, timeout124, prekid130 i ponovni
start bez ponovne instalacije nepromenjenih zavisnosti. Start sa preusmerenim
izlazom prošao je u okviru navedene kompletne provere. Start u stvarnom pseudo-terminalu
sa `--odbrana` takođe je prošao; runtime je potvrdio `rate(5 minutes)` i concurrency1.
Ručni Ctrl+C u pseudo-terminalu prekinuo je korak sa izlazom130.

## Preimenovanje i artefakti

Stari `hello-lambda` servisi ugašeni pre pokretanja `ev-punjaci`.
Compose mreža se izvodi iz imena projekta, a browser test deli mrežni prostor
servisa `ministack`. Nema hardkodovane stare Lambda mreže niti Docker socketa
u MiniStack mount-ovima. Stvarni API i funkcije potvrđeni runtime/browser proverama.

Pregledan Lambda ZIP: samo8datoteka iz `functions/`, bez npm paketa.
Sajt dobija četiri sopstvena statička fajla; Leaflet/markercluster imaju svoje tačno
pinovane CDN URL-ove i SRI. npm audit:14 (5critical/3high/6moderate), sve u razvojnom
stablu, `npm audit --omit=dev`:0. Bez promene verzija ili prinudnog ažuriranja.

## Generalne probe

Dva nezavisna GitHub klona grane `feature/startup-final-review`, commit
`507011437441302507c3daf99e91915d10ca544d`. Pre svakog klona ugašen emulator;
`.env` prenet samo komandom `cp`, bez čitanja vrednosti. U novom klonu nema
`node_modules` ni `work/`. Izvršeni su koraci iz README-a i zatim puna provera.

| Proba | Start do pune adrese | Kloniranje do spremnog sajta | Cela provera | Rezultat |
|---|---:|---:|---:|---|
| 1 | 38,35 s | 40 s | 53,74 s | 221 Python / 49 Node / 80 browser; exit=0 |
| 2 | 38,24 s | 41 s | 54,29 s | 221 Python / 49 Node / 80 browser; exit=0 |

Oba radna stabla ostala su čista; `work/` nije napravljen. Ponovljeni start unutar
pune provere uspeo je bez ponovne instalacije nepromenjenih zavisnosti. Izlazi su
sačuvani lokalno kao `test-results/checks/final-rehearsal-1.txt` i
`test-results/checks/final-rehearsal-2.txt`; slike imaju odvojene foldere.
Docker slike su bile ranije preuzete, a registry cache može biti topao. Vremena
ne predstavljaju preuzimanje svih slika na potpuno praznom računaru.

Naknadna dopuna menja samo dokumentaciju rezultata i komentar o postojećim
isključenim animacijama, bez promene izvršivog ponašanja ili postojećih testova.

## Granice potvrde

Istorijski zakazani pad27.12u19:00:48.373Z ima sačuvan samo `error_type=RuntimeError`.
Uzrok nije potvrđen. Sledeći zakazani uspeh20:00:44.469Z sa128zapisa jeste zabeležen.
Dva ranija automatska uspeha rasporeda na5min zabeležena su na300,02s razmaka;
ne predstavljaju tvrdnju da svaki budući poziv uspeva.

Privatni repozitorijum i pristup predavača, slanje mejla, tačno vreme/učionica i
stvarna samostalna odbrana ostaju obaveze autora. Nije slat mejl niti menjana
vidljivost repozitorijuma. Nativni Windows/macOS i pravi AWS nisu proveravani.

## Vraćeno završno okruženje

Posle obe probe aplikacija je ponovo postavljena iz `/home/petar/Desktop/ev_punjaci`.
Runtime provera potvrdila je `rate(60 minutes)`, concurrency1, 128 tadašnja zapisa,
Query/Scan/GetItem rezultate, IAM konfiguraciju i javni S3 sa odgovarajućim tipovima.
S3 `app.js` ima isti SHA256 kao izvorni fajl. Stari i novi test hash-evi ostali su isti;
provera trenutnog ključa kroz celu lokalnu Git istoriju i odsustva `.env` u istoriji
završila je sa exit=0. Ta provera ne tvrdi da može prepoznati svaki nepoznati nekadašnji ključ.

Pregledane završne slike stranice na računaru i popup-a na telefonu. U tim testovima
OSM pločice su lokalna prazna zamena; to nije provera dostupnosti pravih OSM pločica.
