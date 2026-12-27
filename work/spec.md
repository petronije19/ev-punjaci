# Specifikacija — važeća faza 2

**Provereno:** Petar je odobrio početni plan, priključke, noreply, ručni oporavak i prvi commit50f9bfa. Odgovore za prvi commit pripremio je uz Claude pomoć. Faza2 je odobrena na posebnoj grani; učenje je29.12 i ne blokira rad. Claude chat pregled ranije je obuhvatio dokumente/OCM merenje, ne ovaj kod.

Problem: mapa Srbije pretražuje sačuvane punjače po gradu, bez OCM poziva pri svakom otvaranju. Obim: minimum PDF-a, Bolji grad u fazama2/3 pre API-ja, Cela Srbija, Detalji. Bez pravog AWS-a i tvrdnje o trenutnoj raspoloživosti.

## Faza 2 — kriterijumi i dokaz
| Ponašanje | Kriterijum | Status |
|---|---|---|
| Normalizacija | Veličina slova, latinica/ćirilica, Unicode dijakritici, razmaci i dogovorene reči; ista funkcija za upis/pretragu | Provereno unit testovima |
| Kanonski grad | Inđija/Indjija/Indija/Инђија isti ključ; gradske opštine i pregledana pridružena naselja nisu odvojeni gradovi | Provereno unit testovima i izvorima |
| Novi Sad/Beograd | Futog i16 novosadskih naselja→NoviSad; Sremčica/Borča/Vrčin i beogradske opštine→Beograd | Provereno unit testovima i izvorima |
| Niš/Palilula | CrveniKrst/Medijana/Pantelej/NiškaBanja→Niš; kvalifikovane Palilule imaju tekstualni alias. Bare Palilula bira samo Beograd/Niš po koordinatama unutar15km | Provereno unit testovima; bez koordinata/vanpraga unknown |
| Bolji grad | Upotrebljiv tekst ima prednost; kada nedostaje, najbliži od167 referentnih centara do15km uključivo; dalje unknown | Provereno unit i real-snapshot testom |
| Poreklo | townRaw original, town/townLabel kanonski, townSource=text/coordinates/unknown, townDistanceKm za koordinate | Provereno čistim converter-om |
| ID i koordinate | Pozitivan integer ili string ASCII cifara→kanonski ID; bool/loši ID ili nefinite/nevažeće koordinate→ValueError | Provereno unit testovima; handler obrada tek faza3 |
| Brojevi | Koordinate/snaga/udaljenost Decimal, bez float-a u item-u; nula i false sačuvani | Provereno unit testovima |
| Priključci/mesta | Samo potpun neprazan Quantity zbir, inačeN/A; NumberOfPoints odvojeno | Potvrđeno od Petra, provereno unit testovima |
| Detalji/optional | Konektori/snaga/cena/provajder sačuvani; nedostajući optional None, bez izmišljanja | Provereno unit testovima |

**Dokazi:** RED36:123 pada,8 prolazi; GREEN37:131 prolazi; hash36/38 neizmenjen; realni svedeni snimak40:128 konverzija,57text/69coordinates/2unknown. Ovo nije dokaz DynamoDB-a/API-ja/browsera.
Referenca: GeoNames RS sa poređenjem zvaničnog RZS SIFOPS,167 tačaka/145 kanonskih sedišta. Od204 zvanična teritorijalna reda,175 je povezano u RS obuhvatu (uključujući zbirne gradove/alias centre),29 je van RS izvoza i eksplicitno navedeno. Ne tvrditi potpunost svih zvaničnih prostornih jedinica. Audit cele stare liste i novog spiska: municipal-reference-review.md,evidence/32c.15km ostaje odobren projektni prag posle merenja:68/70 ranije bez grada sada dobija grad; dva Kopaonik primera15,81km odRaške unknown. Slaganje teksta56/58; Šašinci zadržavaju SremskuMitrovicu i OMVBeška izvorni NoviSad uprkos bližoj Rumi/Inđiji. To nije dokaz administrativnih granica.
Bare normalize_town('Palilula') ostaje rezervisani ključ palilula; resolve_town ga ne upisuje bez razrešenja. Budući API za samu Palilulu bez koordinata daje400 i traži naziv grada. Izvorni tekst van statičke liste ostaje upotrebljiv ako nije placeholder, ima slovo i trimovanu dužinu1–100. Nema Beograda iz prefiksa11.

## Sledeće faze — još nije implementirano
- Jedan OCM zahtev RS/maxresults10000, period60/5 jednim podešavanjem i početni invoke; dva uzastopna automatska poziva u logu.
- HTTP/JSON/top-level greška,prazno,limit,višeod20% loših sirovih redova ili pad ciljnog broja>20% prema kompletnom Scan-u odbija sve promene. Jedan loš se preskače/loguje, njegov poznati stariID je zaštićen.
- Duplikati: validan red, najnoviji validanUTC DateLastStatusUpdate, lex-min kanonskiJSON; isti rezultat za permutacije. Provera→sviupisi→brisanjeodsutnih, bez statezapisa. R/B/O/S/V/P/N definicije ostaju u plan.md. Tačno20% prolazi.
- API GET/chargers?town= sa Query/paginacijom, validacija400, prazno200/count0, greška500; CelaSrbija all=true Scan, Detalji GetItem200/404/400. Bez OCM poziva iz browsera.
- Na vrhu Grad/Pretraži, kanonski grad rezultata; markeri na Srbiji i popup sa nazivom,adresom,izvornimgradom/poštanskim,priključcima,verifikacijom,ID; koordinatni grad posebno označen; mesta odvojeno; N/A/false/0, count, stanja, textContent, tastatura/telefon i atribucijeOCM/OSM/GeoNames/RZS.
- Jedna startkomanda,README,noviklon/startdvaput,ključsamo.env i ignorisani artefakti. Mejl do30.12.2026.12h,link/samostalanrad,odbranaistogdana na svomračunaru,startodpočetka. Vreme/učionica nepoznati.


## Dokumentovano ograničenje — Brestovac
Najbliže referentno sedište nije nužno prava opština. Za Ledi MS Brestovac264470, izvor nema Town; postojeći algoritam daje Doljevac7,11km, Leskovac je17,46km. Zvanični UAP spisak i Putevi Srbije potvrđuju naselje Brestovac pod Leskovcem; tačna pripadnost samog tačke punjača nije dokazana bez granica. Izvori i razdvojeni statusi u geography-limitations.md/evidence53. Prag ostaje15km; nema promene algoritma/liste ili izuzetka po punjaču. Koordinatni grad u UI-ju ostaje označena procena, ne administrativna potvrda.


## Dopuna 2026-12-27 — pregled detalja i radni tok
Provereno merenjem04b:128 istihID-jeva u compact=true/false, bez promena gradova/koordinata/Quantity/brojamesta. Compact=false daje sve nazive konektora128/128 i naziv izvora128/128; snaga barjednog123/128, svih122/128. Izabrano compact=false umesto zasebnog referentnog zahteva/cache-a: jedan HTTP poziv po osvežavanju, bez nove zavisnosti. Reference/ConnectionType i DataProvider se vraćaju uz lokacije; merenje je dokaz za ovaj snimak, ne obećanje buduće potpunosti.
Petar je prijavio Claude čitalački pregled towns.py i charger_data.py i dobru strukturu; to nije izvršavanje testova ili nezavisan pregled budućih handlera.
Palilula API:400 sa objašnjenjem da naziv postoji u Beogradu i Nišu i zahtevom da se upiše grad; faza5 prikazuje tu poruku. dataProviderUrl se u fazi5 pretvara u link samo za http:// ili https://; ostali stringovi nisu linkovi.
Ograničenje: tekst ima prednost. Punjač sa tekstom Zlatibor traži se pod Zlatiborom, dok obližnji bez teksta može biti pod Čajetinom. Nema izuzetaka po punjaču,15km ostaje.
Novo pravilo Petar: učenje29.12 bez blokiranja rada; lokalni dnevnici ignorisani. Faza2 provere55/56 exit0, odobren PR1 i merge. Faze3/4 zasebne grane, testovi pre koda, autonomni commit/push posle testova/tajni; merge čeka Petra.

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

### Cela Srbija
Dugme „Cela Srbija“ šalje GET /chargers?all=true. Paginiran Scan uključuje i punjače bez town; za gradove ostaje Query TownIndex. Scan je ovde opravdan jer se traži ceo mali nacionalni keš, bez filtera; za veliku tabelu trebalo bi drugačije rešenje. Samo getChargers dobija dodatni Scan na tabeli, bez pristupa ključu ili upisu. Provere: test_all_chargers.py, all-serbia.spec.js i nezavisno poređenje API-ja sa svim Scan ID-jevima u check-api-runtime.py. Ciljani125 exit0; puni126 proveriti pre commita.

### Grupisanje markera
Leaflet.markercluster1.5.3 (MIT, https://github.com/Leaflet/Leaflet.markercluster) učitan je sa tačnim CDN URL-om, izračunatim SRI i crossorigin. Klik ili Enter na grupu približava mapu ili razdvaja poklopljene markere, pa je svaki ID dostupan. Brojač je broj punjača, ne simbola. Merenje127: u tadašnjih128zapisa nema istih koordinata; kontrolisani test proverava3ID na istom mestu. Unit test čuva njihove različite identitete kroz konverziju, API provera poredi sveID sa tabelom. Bez animacija: izbegava prelazni dupli prikaz i smanjuje pokret. Privremene slike/trace ostaju lokalni.

### Detalji punjača
„Više detalja“ u prozorčiću otvara pristupačan dijalog i šalje GET /chargers/{id} našem API-ju. getCharger čita samo GetItem sa primarnim ključem chargerId, vraća200/400/404 i bezbedan500. Posebna DetailRole ima samo GetItem na tabeli, bez Scan/Query/upisa i bez OCM ključa. Prikazuju se tip, snaga i količina svakog konektora, cena i izvor/licenca. N/A nije0; tekst je textContent, link samo http/https. Zatvaranje ili timeout prekida čekanje; Escape zatvara dijalog. Testovi: test_get_charger.py, test_details.mjs, details.spec.js, check-details-runtime.py.139/140 ciljanoGREEN; konačni puni dokaz144.
