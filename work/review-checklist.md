# Pregled faza3/4 prema serverless checklist-u

Ovo je samopregled istog autora, ne izmišljeni nezavisan pregled.

| Stavka | Provereno / granica dokaza |
|---|---|
| Accesspatterns preključeva | architecture pristupnatabela, indeksTownIndex |
| Scan/Query potpunestranice | unit i pravi3000,22/32; produkcionihelperi kompletni |
| Decimal/nemaemptyGSI | unit131 i stvarni128DDB,15/25 |
| Duplikati/skip/poznatID/obe20% | RED02/GREEN18, realDDB13; tačno20prolazi |
| Upsertpredelete/partialfailure | fakefailuretests+13; nema atomicrollback, READMEoporavak |
| Clientreuse/timeout/idempotency | dbmoduleclient, lazyimport;15/25 i unitponavljanje;Scan nijesnapshot |
| Raspored/default |19dva5min/300.02s;25/35default60;1concurrencyAPIpostdeploy |
| IAM |33tačneDDBakcije/resursi po roli; nije realAWSenforcementtest |
| Input400/Palilula/unknown/500 | RED28/GREEN29/realHTTP34 |
| CORS |34/35 GET/našorigin,tuđinemadozvolu,204preflight; nijebrowserproba |
| OCMheader/secret |fetchtest15stimeout/header,35secretOK;33keyonlysync |
| Novezavisnosti | nema; pinnedtestdependencies nepromenjeni |
| UI/S3/popup/link/phone/attribution | tek5; ništaodovog nijeprikazanokaoprovereno |
| CeoSrbija/detalji/start/freshclone | faze6/7, nisu urađene |
| Student/independentreview | čekaPetrova40; Claudeznačitanitowns/converter, nehandleri |

Geografska ograničenja ostaju:29zvaničnihredovavanGeoNamesizvoza,15km nijeadministrativnagranica, Brestovac/Doljevac, tekstZlatibor/fallbackČajetina. NemaIDizuzetaka.
