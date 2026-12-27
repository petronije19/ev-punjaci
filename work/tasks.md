# Zadaci — faza 2 na feature/town-normalization

- [x] Prvi student baseline30 pročitan,exit0; dva odgovora tačna uz deklarisanuClaude pomoć | defense/AI_USAGE.
- [x] Tajne ponovljene i prvi commit50f9bfa napravljen,gitlog prikazan |31,34.
- [x] gh instalacija i lična prijava petronije19,privatanrepo i prvi push main | evidence/41, početni commit50f9bfa; faza2 je kasnije spojena kroz PR1.
- [x] GeoNames RS sedišta upoređena sa RZS šiframa |167tačaka/145kanonskih,175/204povezano,29vanRSizvoza;32/32b/32c i municipal-reference-review.md.
- [x] Pregled cele stare liste,povezana naselja i Niš/Palilula |sourceaudit,statičkialiasi; istraživački propust nazivaBelgrade i nerazrešenePalilule ispravljen pretestova,stariizlazi ostaju.
- [x] Ponovljeno merenje,samo promene/unknown/neslaganja |33b:68/70,2unknown,56/58;15kmopravdan,nastavak bezčekanja.
- [x] Testkontejner i zaključaneverzije |35/39;Python3.11.18,bez.envubuildcontext-u.
- [x] Testovi prvo napisani,prazniinterfejsi bezimplementacije,dobijenRED |36:131prikupljen,123fail/8pass,bezimportgreške;hash36.
- [x] Normalizacija,geofunkcija,statičkipodaci i čistconverter |37:131pass;38isti testhash.
- [x] Produkcioniconverter na ranijem realnomsnimku128beznovogOCMpoziva |40:57text/69coordinates/2unknown;jednaPalilulaprešlautekategorijukoordinate.
- [x] Petrove provere55/56 exit0, hash51 potvrđen; PR1 odobren i spojen.
- [ ] NezavisanClaude pregled koda ovefaze | Petar je prijavio čitalački pregled towns.py/charger_data.py; budući sync/API nisu pregledani.
- [x] Novo pravilo: učenje29.12; pitanja i objašnjenja ostaju lokalno, nisu blokada.
- [x] Faza3: handler validacija/skip/duplikati/obe20%zaštite,Scan/upis/brisanje,IAM,dvaautomatskapoziva | prvoRED,paimplementacija,logovi iMiniStack.
- [x] Faza4 API/paginacija/CORS/400zaambiguity | RED/GREEN/lokalniHTTP.
- [ ] Faza5 S3/UI/popup/poreklo/count/N/A/false/0/tastatura/atribucije | browser iPetrovaprovera,svi minimumi.
- [ ] Faza6 CelaSrbija paDetalji | Scan/GetItem,testovi idokazi.
- [ ] Faza7 start/README/oporavak/noviklon/proba | jedna komanda,startdvaput.
- [ ] Faza8 final/checklist/tajne/repodostupnost/kapijaC/mejl | odobrenje pre slanja.


- [x] Naknadno odobreno samo formatiranje functions/tests | 47prehash/AST,49formatter,50bistiAST,57formatdiff; konstante/očekivanja nepromenjeni.
- [x] Puni suite posle finalnog formata |52b131pass;novi hash51,stari36ostajeistorija; razlog promeneSHA uAI_USAGE.
- [x] Pravilo commitporuka i cela prva poruka provereni |48bbezpomena/trailera,istorijaisti50f9bfa.
- [x] Brestovac zvaničnoistražen i ograničenje dokumentovano |53 i geography-limitations.md;15km/reference/IDizuzeci nepromenjeni.
- [x] Konačne55/56 exit0 i Petar odobrio commit/push/merge faze2.


## Dopuna 2026-12-27 — pregled detalja i radni tok
Provereno merenjem04b:128 istihID-jeva u compact=true/false, bez promena gradova/koordinata/Quantity/brojamesta. Compact=false daje sve nazive konektora128/128 i naziv izvora128/128; snaga barjednog123/128, svih122/128. Izabrano compact=false umesto zasebnog referentnog zahteva/cache-a: jedan HTTP poziv po osvežavanju, bez nove zavisnosti. Reference/ConnectionType i DataProvider se vraćaju uz lokacije; merenje je dokaz za ovaj snimak, ne obećanje buduće potpunosti.
Petar je prijavio Claude čitalački pregled towns.py i charger_data.py i dobru strukturu; to nije izvršavanje testova ili nezavisan pregled budućih handlera.
Palilula API:400 sa objašnjenjem da naziv postoji u Beogradu i Nišu i zahtevom da se upiše grad; faza5 prikazuje tu poruku. dataProviderUrl se u fazi5 pretvara u link samo za http:// ili https://; ostali stringovi nisu linkovi.
Ograničenje: tekst ima prednost. Punjač sa tekstom Zlatibor traži se pod Zlatiborom, dok obližnji bez teksta može biti pod Čajetinom. Nema izuzetaka po punjaču,15km ostaje.
Novo pravilo Petar: učenje29.12 bez blokiranja rada; lokalni dnevnici ignorisani. Faza2 provere55/56 exit0, odobren PR1 i merge. Faze3/4 zasebne grane, testovi pre koda, autonomni commit/push posle testova/tajni; merge čeka Petra.

Provereno završno faza3:19 exit0, dva automatska sync-a15:45:50.079/15:50:50.099UTC, razmak300.02s, oba128bezgreške. Deploy24 i runtime25 potvrđuju povratak na rate60minutes i reservedConcurrency1. Role/schema26 potvrđuje Sync samoScan+BatchWriteItem na chargers-local; to nije AWS enforcement test. Faza3 spremna za nezavisnu Petrovuproveru; radna grana se commituje/pushuje bez merge-a u main po novom pravilu. Faza4 dalje zasebno, API pre UI-ja.

## Završeno do faze4 (27.12)
Provereno agentovim35 exit0:178unit,hash51/17/27OK; API QueryTownIndex sa svimstranicama,29istihIDzaBeograd/Београд/Zemun i podudaranje saScan128. Palilula400 jasnoporukomBeograd/Niš; unknown200/0; greške500 bezinternals. CORS:našS3origin/GET,tuđinemadozvolu,preflight204. Realhelper3000pagination32; role33 i keyonlysync. Raspored je60 posle dokazana dva5min/300.02s19. Petarjošnijepotvrdio ovefaze; mainima samofazu2, PR2/PRfaze4 čekaju njegovuproveru. Učenje29.12lokalno. UI/S3/CelaSrbija/Detalji/start/freshclone ostaju buduće faze.

## Prihvaćen pregled faza3/4, 27.12
- [x] Student40 se završava sa exit=0; odobreno spajanje posle ispravki.
- [x] Claude je pročitao diff functions/serverless/scripts bez pokretanja; nema blokera uz prihvaćene ispravke A.
- [x] Bezbedni uzroci OCM grešaka; RED42/GREEN44 i hash41, statusi401/403/500, timeout, mreža, lošJSON, bezključa ulogu.
- [x] Validacija pozitivnog celog intervala predeploy-a i minute/minutes; NodeRED43/GREEN45, stvarni1/5/60 dokazi47–52; trenutno60.
- [x] Nema duplihlogova uz postojeći root handler, javni parse_charger_id i jedan skupID-jeva.
- [x] Privremena provera je u work/, ne scripts/.
- [ ] Faza7: jedna trajna provera celog projekta; scripts/set-local-concurrency.sh mora biti uključen u trajnu start skriptu. Privremene fazne provere se tada povlače.

## Faza 5 — provereno 27.12
Stranica, bez novog okvira, otvara Beograd; zajednička normalizacija ostaje u API-ju.
HTML form ima oznaku Grad, dugme Pretraži i radi na Enter. Leaflet markeri su dostupni tastaturom;
izričit keydown za Enter/Space uveden je nakon neuspele browser provere67, ista provera71 sada prolazi.
Svi dinamički tekstovi prozorčića grade se DOM čvorovima i textContent; URL izvora je samo http/https.
N/A,0,Ne i broj mesta odvojeni su od priključaka. Poreklo koordinatnog grada jasno je označeno.
Brojevi0/1/2/5/21 imaju odgovarajuće oblike. Brojač poslednjeg zahteva proverava se posle response i JSON await-a.
Pravi API u browseru: Beograd/Београд/Zemun daju29 istihmarkera; dodatni razmaciNoviSad rade,
Palilula objašnjava400, nepoznatgrad0. Simulirani500 i starisporaJSONtela provereni su zasebno; nisu predstavljeni kao kvar stvarnogservera.
S3 stvarno služi4fajla sa MIME tipovima; policy ima samoGetObject naobjektima. Bucketroot uMiniStack-u vraćaRESTlisting,
zato javna adresa izričito navodi index.html. Browser63 pokazao problem, regresioni65→66, puni71 exit0.
Prve slike71 uhvatile su zoomprelaz; nove stabilne73 su pregledane za1440x1000 i390x844.
Minimalna pokreni.sh ispunjava obavezanjednokomandni start: bezresetovanja, Dockerup/npmci/deploy+concurrency/invoke/upload.
RED68 bezskripte, GREEN70 i ponovljeni72 exit0. Faza7 i dalje pravi trajni checker i konačnu probu/odbranu.
Nema nove biblioteke ili verzije; package-lock nepromenjen. Chrome159/Node22 CDP provera je uwork/, bez dodatka udependency.
Python188 i Node46 testova, neizmenjeni hash-evi, stvarniS3/API/CORS/browser u zajedničkom74 exit0.
Main je bd5386f poslePR2 i ispravkeGit toka krozPR4; faza5 ostaje nafeature/charger-map bezmerge-a.
