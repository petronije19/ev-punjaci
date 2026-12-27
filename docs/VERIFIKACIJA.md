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

Dve završne probe novih klonova još nisu izvršene. Rezultati i vremena će biti
upisani tek posle izvršavanja. Docker slike i npm registry cache mogu biti topli;
„od nule“ znači novi folder bez node_modules i bez memorijskog stanja emulatora.

## Granice potvrde

Istorijski zakazani pad27.12u19:00:48.373Z ima sačuvan samo `error_type=RuntimeError`.
Uzrok nije potvrđen. Sledeći zakazani uspeh20:00:44.469Z sa128zapisa jeste zabeležen.
Dva ranija automatska uspeha rasporeda na5min zabeležena su na300,02s razmaka;
ne predstavljaju tvrdnju da svaki budući poziv uspeva.

Privatni repozitorijum i pristup predavača, slanje mejla, tačno vreme/učionica i
stvarna samostalna odbrana ostaju obaveze autora. Nije slat mejl niti menjana
vidljivost repozitorijuma. Nativni Windows/macOS i pravi AWS nisu proveravani.
