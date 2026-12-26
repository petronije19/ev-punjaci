# Nezavisan pregled — gotovi promptovi

Status: **Provereno prema Petru:** Claude chat pregled spec/plan/tasks i OCM merenja obavljen je i nalazi su prihvaćeni; ceo repo nije pregledan. Prompt ispod služi budućem širem pregledu i još nije izvršen nad repozitorijumom. Ne prosleđivati .env, .serverless ili node_modules arhivu drugom alatu.

## Claude — faze 0 i 1, posle odobrenja i pre prvog commita

```text
Radi nezavisan pregled, bez izmene fajlova i bez commita, nad projektom „EV punjači u Srbiji“.
Pročitaj AGENTS.md, CLAUDE.md, docs/ZADATAK.md, projekat.pdf i ceo skill
.claude/skills/evidence-driven-cloud-project/SKILL.md sa sve tri reference.
Zatim pročitaj work/architecture.md, research.md, spec.md, plan.md, tasks.md,
ISSUES_LOG.md, manual-checks.md, docs/AI_USAGE.md i stvarne dokaze work/evidence/.
Ne otvaraj .env i ne čitaj .serverless. Tajne nikada ne ispisuj.
Petar radi samostalno; nalog petronije19; predaja 30.12.2026. u 12h.
Upotreba AI-ja je dozvoljena prema Petrovoj izričitoj potvrdi sa predavanja.
Plan je Petar odobrio uz sedam dopuna iz spec/plan/tasks; aplikativni kod još nije menjan.
Početni deploy bez resursa nije aplikacija. Pregledaj i work/probes, geography-measurement.md i stvarne OCM/GeoNames dokaze evidence/18 i22–25.
Proveri usklađenost svih obaveznih zahteva sa PDF-om, koji ima prvenstvo.
Proveri minimalnost plana, pristupe bazi pre ključeva, paginaciju, normalizaciju i opštine,
Quantity naspram NumberOfPoints, nedostajuće podatke i nevalidne koordinate,
jedno runtime preuzimanje10000, obradu loših/duplih redova, zaštite pada i >20% loših, Scan broj bez state zapisa, OCM granice i politiku upita,
razliku deklarisanog i izmerenog runtime-a, IAM/CORS/S3, XSS, tajne i plan testiranja.
Proveri da dokazi zaista potvrđuju tvrdnje i da studentska provera nije izmišljena.
Za svaki nalaz navedi ozbiljnost, file:line, posledicu, dokaz i najmanju potrebnu izmenu.
Proveri svih17 opština, Indija alias, prednost teksta, geofallback/poreklo/granicu i slabiji partial-failure oporavak bez state-a.
Razdvoji blokere prvog commita, pitanja za Petra i kasnije implementacione provere.
Za svaku tvrdnju napiši Provereno (dokaz), Neprovereno ili Pretpostavka.
Vrati i ocenu: spremno za Petrovu kapiju B / potrebne izmene, bez davanja odobrenja u Petrovo ime.
Ne traži API ključ. Ne uvodi usluge ili biblioteke i ne menjaj testove.
```

## Claude — posle svake veće implementirane faze

```text
Pročitaj važeće AGENTS.md i skill sa referencama, work/HANDOFF.md i poslednji WORK_LOG.
Uradi samo nezavisan pregled trenutne faze opisane u HANDOFF, bez izmene fajlova.
Uporedi diff sa odobrenim planom, docs/ZADATAK.md i serverless checklist-om.
Proveri pune RED/GREEN izlaze, iste hash-eve testova, integracione dokaze i odvojenu Petrovu proveru.
Ne otvaraj .env ili .serverless. Ne tvrdi da si pokrenuo ono što nisi.
Nalazi: ozbiljnost, file:line, način reprodukcije, posledica, najmanja ispravka.
Posebno označi manjkave dokaze, preširoke dozvole, nepotpunu paginaciju i progutane greške.
Vrati blokere za kapiju B i dva kratka predloga ispitnih pitanja; ne odobravaj commit umesto Petra.
```

Gemini se uključuje samo ako ostane konkretna nerešena odluka; tada mu se daje pitanje, alternative i relevantni izvori bez tajni. Još nije bilo takve konsultacije.
