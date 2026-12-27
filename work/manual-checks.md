# Faza 2 — Petrova nezavisna provera na kapiji B

Početna provera30/odgovori uz Claude pomoć završili su prvi commit50f9bfa; main je na privatnom GitHub repou. Ovo je nova provera grane feature/town-normalization. Faza2 još nije commitovana. Odgovore na nova pitanja Petar piše sam.

## Komande iz projekta
```bash
docker compose --profile test build test
bash -o pipefail -c '{ docker compose --profile test run --rm test; code=$?; echo "exit=$code"; exit "$code"; } 2>&1 | tee work/evidence/2026-12-26-55-student-formatted-stage-two-GREEN.txt'
sha256sum -c work/evidence/2026-12-26-51-formatted-test-hashes.sha256
git status -sb
git --no-pager diff --stat
git --no-pager diff --cached --stat
git --no-pager diff --cached -- functions/towns.py functions/charger_data.py docker-compose.yml tests/test_towns.py tests/test_charger_data.py
bash -o pipefail -c '{ bash scripts/check-no-secrets.sh; code=$?; echo "exit=$code"; exit "$code"; } 2>&1 | tee work/evidence/2026-12-26-56-student-formatted-stage-two-secrets.txt'
```
Očekivano:131 passed iexit0, oba testhash-aOK, aktivna granafeature/town-normalization, početni main nije izmenjen. Sadržaj faze2 je pripremljen u indeksu radi stvarnog diff-a; običan diff-stat je prazan ako nema novijih izmena. Nova studentska evidence55/56 su untracked do pregleda/dodavanja. Nema.env/.serverless/node_modules/ZIP-a u snapshotu. Secret-checkOK/exit0.

## Proveri konkretne primere čistog koda
```bash
docker compose --profile test run --rm test python -c 'from functions.towns import resolve_town; print(resolve_town("Futog", 45.23874, 19.71416)); print(resolve_town("Palilula", 43.32472, 21.90333)); print(resolve_town(None, 43.86083, 21.40778)); print(resolve_town(None, 0, 0))'
```
Očekivano redom: novi sad/text; nis/coordinates; paracin/coordinates sa udaljenošću<1km; town=None/unknown. Nema OCM poziva ni pisanja baze. Poredi townSource i townLabel, ne samo ključ.
Otvori pune dokaze RED36-stage-two-RED.txt i GREEN37-stage-two-GREEN.txt ihash38, sa punim datumom u folderu. RED prikuplja131 test,123 pada/8 prolazi zbog nedostajućeg ponašanja, ne importa; GREEN isti131 prolazi. Ne menjaj testove radi poklapanja.
Pregledaj municipal-reference-review.md i municipal-remeasurement.md: poređenje punog zvaničnog spiska,29 van RS izvoza, promene, dva unknown i dva neslaganja. town_reference.json je zamrznut podatak sa izvorom/licencom, ne ručno nagađana lista.
Nema nove aplikativne browser provere: API i mapa još nisu implementirani. Stari StackDeck URL može ostati dostupan, ali ne dokazuje ovu logiku. Claude kod pregled ove faze još nije obavljen; prompt u review-prompts.md. Raniji Claude chat pregled i pomoć kod prvih odgovora nisu ovaj pregled.

| Provera | Agent | Petar |
|---|---|---|
| Full suite |52b posle formatiranja:131pass/exit0 | čeka55 |
| Testhash |51:novi hash-eviOK;50b:isti AST | čeka njegov izlaz |
| Realni raniji snimak |40:128pretvoreno,57text/69coordinates/2unknown | čeka pregled |
| Tajne | poslednja agentova provera pre kapije B | čeka56 |
| Primeri/diff | agentov kod i dokazi dostupni | čeka njegova opažanja |
| Pitanja | objašnjenje/pitanja u defense.md | odgovara sam, još nema odgovora |

Nema commita faze2 dok Petar ne prijavi provere, odgovori i odobri kapiju B. Predlog kasnijeg naslova: `Normalize towns and convert charger data with coordinate fallback`.


## Naknadno odobreno formatiranje i ograničenje
Petar je izričito dozvolio samo formatiranje tests/functions bez promena vrednosti/ponašanja. Black25.1.0 sa79 kolona i prelom komentara razdvojili su naredbe i dodali razmake; identičan AST svih8Python fajlova u50b (uključuje konstante i očekivanja). Stare hash-eve36/38 ne brišemo; sada proveravaj51. Novi fullsuite52b:131pass. Otvori i geography-limitations.md za Brestovac; u diff-u proveri da nema ID izuzetka ili promene praga/liste. Pitanja faze2 iz defense.md ostaju ista; još nema odobrenja commita.
