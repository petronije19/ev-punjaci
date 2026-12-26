# Provera prema serverless checklist-u — posle odobrenja kapije A

Datum: 26.12.2026. Ovo je pregled plana koji je uradio isti Codex; nije nezavisan pregled koda niti dokaz implementacije. Petar je posebno prijavio ograničen Claude chat pregled spec/plan/tasks i OCM merenja; nalazi prihvaćeni. **Provereno čitanjem** gde piše da plan nešto pokriva; **Neprovereno** za svako buduće izvršavanje. Status „ne“ znači da još nema implementacije/dokaza, ne da je test već pao.

| Stavka iz skill reference | Trenutni status / gde je planirana provera |
|---|---|
| Pristupi pre ključeva | da, architecture.md tabela |
| Query/GetItem za česte upite; Scan opravdan | ne implementirano; architecture.md, tasks.md faze 4/6 |
| Query/Scan sve stranice | ne; tasks.md 4/6 |
| Decimal iz str | ne; tasks.md 2 |
| Neprazni indeksni ključevi i nedostajući grad | ne; plan.md i tasks.md 2/3 |
| Batch bez duplih ključeva i retry | ne; tasks.md 3 |
| Jedna normalizacija write/read | ne; tasks.md 2/4 |
| Politika nestalih zapisa | plan da: kontrolisano brisanje i prag>20%; implementacija ne; plan.md, ISSUES_LOG.md |
| Jedna odgovornost i čista logika | ne; plan.md faze 2–4 |
| Klijenti van handlera; timeout/memorija | delimično čitanjem startera functions/db.py:7, bez izvršene Lambde; spec.md predlog limita |
| HTTP timeout kraći od funkcije | ne; spec.md i tasks.md 3 |
| Idempotentnost | ne; tasks.md 3 |
| Loš/prazan odgovor čuva dobre podatke | ne; tasks.md 3 |
| Vidljive greške i kontekst | ne; plan.md i tasks.md 3/4 |
| Validacija API ulaza i 400/404 | ne; spec.md, 404 za detalje ako odobreni |
| Kratke API greške bez internih detalja | ne; tasks.md 4 |
| CORS samo poreklo/metode u upotrebi | ne; tasks.md 4 |
| Precizan IAM bez wildcard akcija | ne; plan.md, tasks.md 3/4/6 |
| Tajne van Git-a i odgovora | ignore i scanner da, evidence/17-GREEN; API još nema |
| Ključ u zaglavlju | ne implementirano; plan.md; nesiguran primer uklonjen iz README-a |
| textContent i validacija spoljnih linkova | ne; tasks.md 5 i 6b |
| Bucket javno samo čitanje objekata | ne; tasks.md 5 |
| Loading/empty/error/success | ne; tasks.md 5 |
| Nedostajuće vrednosti naspram 0/false | ne; spec.md i tasks.md 2/5 |
| Stariji odgovor ne prepisuje noviji | ne; tasks.md 5 |
| Telefon, tastatura, label | ne; tasks.md 5 |
| Atribucija mape i izvora | delimično čitanjem web/index.html:23 i web/app.js:10; nije opaženo u browseru; tasks.md 5 |
| Jedna komanda i ponovljiv start | ne; tasks.md 7 |
| Start proverava preuslove i prekida grešku | ne; tasks.md 7 |
| Verzije pinovane i lock u Git-u | ne kompletno: lock postoji ali još nema commita; node:22-alpine je promenljiv tag, ne menjati bez odobrenja |
| README proveren u novom folderu | ne; tasks.md 7 |

Plan je Petar odobrio uz dopune. Sada se priprema samo indeks/provera i dva pitanja; Petar traži bez commita i bez faze2 u ovom bloku. Claude chat pregled u navedenom ograničenom obimu je obavljen; širi pregled repoa nije. Nijedna buduća stavka nije predstavljena kao prolaz testa.
