# Zadaci — stanje posle faze 5

| Faza | Status i dokaz |
|---|---|
| 0 | Završena: početni repo/identitet/baseline/tajne, Petrov30, commit50f9bfa |
| 1 | Plan i proširenja odobreni na kapijiA, izvori i odluke u spec/plan/research |
| 2 | Završena: normalizacija/grad/konverter,131test, formatAST50b/hash51, student55/56, PR1 |
| 3 | Završena: validacija/skip/duplikati/obe20%zaštite/Scan/upsert/delete, praviDDB13; dva prava5min300.02s19, povratak60 |
| 4 | Završena: QueryTownIndex/paginacija/validacija/CORS, pravi3000helper32; student40 i čitalačkiClaude pregled, ispravkeA |
| 5 | Implementirana i proverena od agenta:188Python/46Node, praviChrome, S3/MIME/policy, one-commandstart iz svežegklona2x. PR5 je otvoren, čekaPetra |
| 6 | Nezapočeta: CelaSrbija paDetalji, svako zasebno uztestove/dokaze |
| 7 | Buduća: trajni full-projectchecker, učvrstiti start i ponoviti završni fresh-clone/odbranu posle svihproširenja; učenje29.12 |
| 8 | Buduća: finalchecklist,repo pristup predavačima,mejl i kapijaC |

- [x] Bolji grad završen kroz2/3/5: GeoNames/RZS audit167tačaka/145kanonskih,175/204povezano,29vanobuhvata;15km/izvornoTown/označenpopup.
- [x] Beograd17opština, Niš aliasi/Palilula, Futog/Sremčica, Inđija alias i Quantity semantika zadržani.
- [x] A: bezbedne OCM kategorije401/403/500/timeout/network/JSON, bezključa; RED42→GREEN44.
- [x] A: schedule validacija i1minute/5minutes/60minutes stvarno47–52; rootlogger jedan događaj53; javni parse_charger_id i jedan set.
- [x] Faza5 testovi pre koda56/57, URL regresija65/66; neizmenjeni unit hash55/64.
- [x] Keyboardmarker67→71 i različit gradEnter75→78, isti browserhash69/76; dodatna jaka provera uchecker-u.
- [x] S3/upload MIME62,pravi API/map29/1, DOM textContent i URL, stanja i staleJSON, desktop/mobile73; završni90.
- [x] Minimalna pokreni.sh radi bez ručnog kopiranja; fresh-clone87/88/89 dokaz. Docker/tmp neuspeh82 i dijagnostika85/86 sačuvani.
- [x] API ključ samoignorisan .env/syncenv; kopija u privremenomklonu i klon uklonjeni. LokalniAI_USAGE/defense ignorisani i nepraćeni.
- [ ] Petar proverava fazu5 kroz work/check-stage-five.sh i ručno prema manual-checks. Ne spajati PR5 do njegove provere.
- [ ] Nezavisan pregled UI/start/upload: spreman work/review-prompts.md, još nije obavljen.
- [ ] Faza7: jedna trajna provera svega; set-local-concurrency.sh ostaje u start putanji (sada preko bin/npm deploy), privremene work/ provere se konsoliduju.

Git: PR2 spojen u main; PR3 je zbog greške gh retarget-a spojen u staru granu, dodatni PR4 je preneo isti odobren kod u main bd5386f bez prepravljanja istorije. PR5 ostaje nespojen.

### Cela Srbija
Dugme „Cela Srbija“ šalje GET /chargers?all=true. Paginiran Scan uključuje i punjače bez town; za gradove ostaje Query TownIndex. Scan je ovde opravdan jer se traži ceo mali nacionalni keš, bez filtera; za veliku tabelu trebalo bi drugačije rešenje. Samo getChargers dobija dodatni Scan na tabeli, bez pristupa ključu ili upisu. Provere: test_all_chargers.py, all-serbia.spec.js i nezavisno poređenje API-ja sa svim Scan ID-jevima u check-api-runtime.py. Ciljani125 exit0; puni126 proveriti pre commita.

### Grupisanje markera
Leaflet.markercluster1.5.3 (MIT, https://github.com/Leaflet/Leaflet.markercluster) učitan je sa tačnim CDN URL-om, izračunatim SRI i crossorigin. Klik ili Enter na grupu približava mapu ili razdvaja poklopljene markere, pa je svaki ID dostupan. Brojač je broj punjača, ne simbola. Merenje127: u tadašnjih128zapisa nema istih koordinata; kontrolisani test proverava3ID na istom mestu. Unit test čuva njihove različite identitete kroz konverziju, API provera poredi sveID sa tabelom. Bez animacija: izbegava prelazni dupli prikaz i smanjuje pokret. Privremene slike/trace ostaju lokalni.

### Detalji punjača
„Više detalja“ u prozorčiću otvara pristupačan dijalog i šalje GET /chargers/{id} našem API-ju. getCharger čita samo GetItem sa primarnim ključem chargerId, vraća200/400/404 i bezbedan500. Posebna DetailRole ima samo GetItem na tabeli, bez Scan/Query/upisa i bez OCM ključa. Prikazuju se tip, snaga i količina svakog konektora, cena i izvor/licenca. N/A nije0; tekst je textContent, link samo http/https. Zatvaranje ili timeout prekida čekanje; Escape zatvara dijalog. Testovi: test_get_charger.py, test_details.mjs, details.spec.js, check-details-runtime.py.139/140 ciljanoGREEN; konačni puni dokaz144.
