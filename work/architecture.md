# Arhitektura — posle prihvaćenog Claude chat pregleda

**Provereno:** faza2 spojena krozPR1; sync/schema na stvarnom MiniStack-u (deploy12, initial14, runtime15, izolovanaDDB provera13). API/UI tek slede. Kod sync: functions/sync_chargers.py:22, schema/role serverless.yml:39. Dva automatska poziva još se pasivno posmatraju19.

## Planirani tok
1. EventBridge na60 minuta ili jednim podešavanjem5 poziva syncChargers; start ga jednom poziva odmah.
2. Jedan OCM zahtev za RS/maxresults10000; validacija i deterministična deduplikacija, logovi loših redova, paginirani Scan stare tabele i obe20% zaštite pre mutacije.
3. Converter daje tekstu prednost. Ako je tekst odsutan/neupotrebljiv, čista funkcija računa najbližu od167 statičkih referentnih tačaka do potvrđenih15km. Nema geoservisa ili dodatne baze. Bolji grad se radi u fazama2/3, pre API-ja.
4. Upiši sve izabrane validne redove, zatim briši stare ID-jeve odsutne iz celog izvornog odgovora. Poznati ID neispravnog reda štiti stari zapis. Nema meta-stavke niti trajnog broja poslednjeg uspeha.
5. Browser dobija stranicu iz S3; GET/chargers?town= ide preko API Gateway-a na getChargers i paginirani Query po TownIndex-u. Stranica navodi kanonski grad rezultata; popup original i poreklo koordinatno određenog grada.
6. Cela Srbija radi paginirani Scan, a Detalji GetItem po ID-ju. Browser nikad ne dobija ključ ili poziva OCM. Redosled proširenja: Bolji grad, Cela Srbija, Detalji.

## Pristupi pre izbora ključeva i dozvola
| Potreba | Ključ/indeks | Operacija | Opravdanje |
|---|---|---|---|
| Punjači grada | TownIndex, partition key town | Query, sve stranice | Redovna pretraga bez cele tabele |
| Prethodni ID-jevi i broj | osnovna tabela chargerId | Scan, sve stranice, ConsistentRead=true | Poređenje nacionalnog skupa, trenutno128; broj nije Count jedne stranice |
| Upis i brisanje nestalih | chargerId kao string pozitivnog OCM ID-ja | BatchWriteItem | Upsert istog ID-ja bez duplikata; delete tek posle svih upisa |
| Cela Srbija | osnovna tabela | Scan, sve stranice | Odobren potpuni nacionalni prikaz |
| Detalj | chargerId | GetItem | Direktan pristup jednom zapisu |

Tabela chargers-local, indeks TownIndex sa projekcijom ALL, bucket ev-chargers-web-local. **Nema __sync_state__ zapisa.** Sync IAM: samo Scan i BatchWriteItem nad tabelom. API pretraga: Query nad tačnim indeksom; nacionalni prikaz dodaje Scan nad tabelom, a detalji GetItem svojoj funkciji. Sync nema GetItem/PutItem, nema wildcard akcija.

## Model podataka i prikaz
`townRaw` je original; `town` kanonski ključ i `townLabel` njegov naziv; `townSource` je text/coordinates/unknown; `townDistanceKm` postoji za koordinatni fallback. Grad ostaje nepoznat tek kada nema upotrebljivog teksta i fallback ne uspe; tada nema GSI ključa i UI prikazuje N/A. Sam prefiks11 nije izvor grada. Tekst van referentne liste ostaje merodavan; svih17 beogradskih opština i Indija alias ostaju.
Koordinate su Decimal; null, false i0 su odvojeni. Priključci su zbir potpunih Quantity ili N/A, a NumberOfPoints je zaseban broj mesta. Čuvati konektore, snagu, cenu i provajdera za detalje.
Odgovor `{chargers,count,town,townLabel}` uključuje poreklo po zapisu. Popup ima „Grad iz izvora“ i, za fallback, „Grad za pretragu: X (određen po koordinatama)“. Koordinatni grad je procena iz najbližeg centra, ne potvrđena administrativna pripadnost.

## Rizici i granice dokaza
Scan ni uz strong read nije snapshot pri konkurentnim piscima; plan zahteva jedan sync i bez drugih pisaca. MiniStack CF nije primenio reserved concurrency; wrapper bin/npm:2 postavlja/proverava direktnim lokalnim API-jem, runtime15 vraća1. Parcijalni upis/brisanje nije atomski rollback; broj u tabeli posle greške nije nužno poslednji uspešni skup. Primer100 starih+100 novih→200, pa retry100 blokiran, pokazan je Petru pre izmene (evidence/22). README opisuje backup, proveru i odobren ručni oporavak; nema tihog spuštanja praga.
**Provereno:** glavni proces emulatora Python3.13.18/boto1.43.124, health MiniStack1.5.41 (evidence/08). **Provereno:** deklarisani Lambda runtimepython3.11, timeout60/memory256, tabela128 i pravilo5min. **Neprovereno:** dva automatska poziva još čekaju; CORS/API/UI tek slede; IAM konfiguracija nije dokaz pune AWS bezbednosne izolacije. Probe paketa ponoviti u projektu. Zajedničko Compose ime hello-lambda (`docker-compose.yml:8`) znači da se pri oporavku ne resetuje slepo celo okruženje.


## Stvarno završeno u fazi 2
functions/towns.py sada sadrži normalizaciju,nearest_town,resolve_town i poreklo; functions/charger_data.py čist to_item; JSON referenca ima167 tačaka/145 kanonskih sedišta, izvor/obuhvat po RZS i GeoNames. sync_chargers sada uvozi čist to_item;153 testova18 uključujehandler/sync. Niš/Palilula i pridružena naselja razrešena su prema odobrenom planu.
Test profil ima samo readonly functions/tests/pytest.ini mountove, bez .env; Docker build context samo requirements i Dockerfile. RED36→GREEN37,hash38 i128record smoke40 dokazuju ovaj čisti sloj, ne cloud servise. Main50f9bfa je pushovan na privatanrepo, faza2 spojena PR1; faza3 je feature/sync-chargers.


## Dokumentovano ograničenje — Brestovac
Najbliže referentno sedište nije nužno prava opština. Za Ledi MS Brestovac264470, izvor nema Town; postojeći algoritam daje Doljevac7,11km, Leskovac je17,46km. Zvanični UAP spisak i Putevi Srbije potvrđuju naselje Brestovac pod Leskovcem; tačna pripadnost samog tačke punjača nije dokazana bez granica. Izvori i razdvojeni statusi u geography-limitations.md/evidence53. Prag ostaje15km; nema promene algoritma/liste ili izuzetka po punjaču. Koordinatni grad u UI-ju ostaje označena procena, ne administrativna potvrda.


## Dopuna 2026-12-27 — pregled detalja i radni tok
Provereno merenjem04b:128 istihID-jeva u compact=true/false, bez promena gradova/koordinata/Quantity/brojamesta. Compact=false daje sve nazive konektora128/128 i naziv izvora128/128; snaga barjednog123/128, svih122/128. Izabrano compact=false umesto zasebnog referentnog zahteva/cache-a: jedan HTTP poziv po osvežavanju, bez nove zavisnosti. Reference/ConnectionType i DataProvider se vraćaju uz lokacije; merenje je dokaz za ovaj snimak, ne obećanje buduće potpunosti.
Petar je prijavio Claude čitalački pregled towns.py i charger_data.py i dobru strukturu; to nije izvršavanje testova ili nezavisan pregled budućih handlera.
Palilula API:400 sa objašnjenjem da naziv postoji u Beogradu i Nišu i zahtevom da se upiše grad; faza5 prikazuje tu poruku. dataProviderUrl se u fazi5 pretvara u link samo za http:// ili https://; ostali stringovi nisu linkovi.
Ograničenje: tekst ima prednost. Punjač sa tekstom Zlatibor traži se pod Zlatiborom, dok obližnji bez teksta može biti pod Čajetinom. Nema izuzetaka po punjaču,15km ostaje.
Novo pravilo Petar: učenje29.12 bez blokiranja rada; lokalni dnevnici ignorisani. Faza2 provere55/56 exit0, odobren PR1 i merge. Faze3/4 zasebne grane, testovi pre koda, autonomni commit/push posle testova/tajni; merge čeka Petra.

Provereno završno faza3:19 exit0, dva automatska sync-a15:45:50.079/15:50:50.099UTC, razmak300.02s, oba128bezgreške. Deploy24 i runtime25 potvrđuju povratak na rate60minutes i reservedConcurrency1. Role/schema26 potvrđuje Sync samoScan+BatchWriteItem na chargers-local; to nije AWS enforcement test. Faza3 spremna za nezavisnu Petrovuproveru; radna grana se commituje/pushuje bez merge-a u main po novom pravilu. Faza4 dalje zasebno, API pre UI-ja.

## Završeno do faze4 (27.12)
Provereno agentovim35 exit0:178unit,hash51/17/27OK; API QueryTownIndex sa svimstranicama,29istihIDzaBeograd/Београд/Zemun i podudaranje saScan128. Palilula400 jasnoporukomBeograd/Niš; unknown200/0; greške500 bezinternals. CORS:našS3origin/GET,tuđinemadozvolu,preflight204. Realhelper3000pagination32; role33 i keyonlysync. Raspored je60 posle dokazana dva5min/300.02s19. Petarjošnijepotvrdio ovefaze; mainima samofazu2, PR2/PRfaze4 čekaju njegovuproveru. Učenje29.12lokalno. UI/S3/CelaSrbija/Detalji/start/freshclone ostaju buduće faze.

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

### Detalji punjača
„Više detalja“ u prozorčiću otvara pristupačan dijalog i šalje GET /chargers/{id} našem API-ju. getCharger čita samo GetItem sa primarnim ključem chargerId, vraća200/400/404 i bezbedan500. Posebna DetailRole ima samo GetItem na tabeli, bez Scan/Query/upisa i bez OCM ključa. Prikazuju se tip, snaga i količina svakog konektora, cena i izvor/licenca. N/A nije0; tekst je textContent, link samo http/https. Zatvaranje ili timeout prekida čekanje; Escape zatvara dijalog. Testovi: test_get_charger.py, test_details.mjs, details.spec.js, check-details-runtime.py.139/140 ciljanoGREEN; konačni puni dokaz144.
