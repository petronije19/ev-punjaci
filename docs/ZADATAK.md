# Doslovna provera zadatka — PDF ima prednost

Autoritet je `projekat.pdf`, odeljci 2 i 3. Ponovo pročitan ceo PDF; tačan izvod je
[108](../work/evidence/2026-12-27-108-pdf-sections-two-three.txt).
Prvi pokušaj izvoda 97 zahvatio je sadržaj/TOC, ne ova odeljka; ostaje istorijski dokaz, a ne važeći izvod.

„Provereno“ znači da postoje izvršeni testovi, uz navedeno ograničenje dokaza.
„Nije završeno“ ne znači da nema preliminarnog koda: konačno prihvatanje skripte i README-a je u fazi 7.
Predaja, pristup predavača i samostalna odbrana ostaju posebne otvorene stavke.

## Odeljak 2: svaka rečenica i svaka stavka prozorčića

| ID | Rečenica ili pojedinačna stavka iz PDF-a | Gde je ispunjeno u kodu i na stranici | Izvršeni test / dokaz | Status |
|---|---|---|---|---|
| 2.0 | „Zahtevi u ovom odeljku su minimum koji projekat mora da ispuni da bi predmet bio položen.“ | Pravilo prihvatanja svih sledećih redova; plan ga ne može ublažiti. | Ova tabela i završna provera faze 8. | Važeće pravilo, ne funkcionalnost. |
| 2.1 | „Aplikacija sama, u redovnim vremenskim razmacima, preuzima najnovije podatke o punjačima sa Open Charge Map servisa i čuva ih kod sebe.“ | `serverless.yml` EventBridge raspored → `syncChargers`; `functions/sync_chargers.py:handler/synchronize`; DynamoDB `chargers-local`. | Dva automatska poziva u dokazu 19, bez ručnog poziva, razmak 300,02 s; sadašnje pravilo 60 min proverava `check-sync-runtime.py`; unit i stvarni uvoz 13/53/105. | Provereno na MiniStack-u; nije test pravog AWS-a. |
| 2.2 | „Korisnik ne čeka da se podaci preuzmu svaki put kada otvori stranicu, jer se prikazuju podaci koji su već sačuvani.“ | `web/app.js:loadChargers` čita naš API; `get_chargers.py` čita DynamoDB bez OCM HTTP-a. | `test_reader_never_requests_ocm`; `e2e/helpers.js` zabranjuje OCM API i proverava nula poziva; svi stvarni browser tokovi 105/111. | Provereno; kontrolisan je browser i reader, nije globalno obarana OCM mreža. |
| 2.3 | „Na vrhu stranice nalaze se polje u koje korisnik upisuje naziv grada (npr. „Beograd“) i dugme za pretragu.“ | `web/index.html`: forma je u `header.site-header`, pored naziva; `style.css` prilagođava telefon. | `layout.spec.js` „PDF search is in the top banner…“: desktop i telefon, `toBeInViewport`, geometrija pre rezultata; RED107 → GREEN111. | Provereno. Stara bočna pretraga nije doslovno ispunjavala zahtev i uklonjena je. |
| 2.4 | „Nakon pretrage prikazuju se samo punjači iz izabranog grada.“ | `get_chargers.py:query_chargers` koristi tačan TownIndex ključ; `app.js:showChargers` crta odgovor. | `real-flow.spec.js` poredi ID-jeve markera sa pravim API odgovorom; nezavisan Scan/API dokaz 34/105; unit uslovi Query-ja. | Provereno za kanonski grad. Zemun je Beograd; koordinatno određen grad je označena procena. |
| 2.5 | „Pretraga ne treba da zavisi od toga kako je korisnik napisao naziv grada: velika ili mala slova, višak razmaka, latinica ili ćirilica.“ | Zajednički `towns.py:normalize_town` na upisu/pretrazi; forma šalje originalni unos API-ju. | `test_towns.py`; stvarni `real-flow.spec.js`; dodatni `pdf-contract.spec.js` poredi varijante sa nezavisnim kanonskim API odgovorom, bez fiksnih brojeva. | Provereno osnovnim testovima; dodatni kanonski invariant ima završni dokaz u 114. |
| 2.6 | „Imajte u vidu da podatke na Open Charge Map unose korisnici, pa ni sami podaci nisu uvek uređeni.“ | `charger_data.py:to_item`, `towns.py:resolve_town`; preskakanje/log i zaštita poznatog ID-ja u sync-u; bezbedan DOM na stranici. | Unit tests za null/loše koordinate/ID/duplikate/normalizaciju; pravi DDB 13; `controlled.spec.js` proverava N/A, 0/Ne, HTML i URL. | Provereno za navedene slučajeve; najbliže sedište ne garantuje opštinu. |
| 2.7 | „Punjači se prikazuju kao markeri na mapi Srbije.“ | Leaflet mapa i markeri u `app.js:showChargers`, početni centar Srbije i fitBounds rezultata. | `real-flow.spec.js` i kontrolisani markeri; slike pre 104 i posle 111. | Provereno. |
| 2.8 | „Klikom na marker otvara se prozorčić sa osnovnim informacijama o punjaču:“ | `bindPopup(popupFor(...))`; `charger-view.js:popupFor`. | `real-flow.spec.js` „a real marker click shows every required popup field“ i kontrolisani click. | Provereno. |
| 2.8a | naziv | Naslov h3 prozorčića, `title`, bezbedan textContent. | Poređenje sa stvarnim API poljem + hostile HTML test. | Provereno. |
| 2.8b | adresa | „Adresa“ iz `addressLine1`. | Stvarni popup i kontrolisana nedostajuća adresa. | Provereno. |
| 2.8c | grad i poštanski broj | „Grad iz izvora“ / „Poštanski broj“; procenjeni grad posebno označen. | Stvarni popup; kontrolisani `townRaw/postcode=null` i coordinate provenance. | Provereno. |
| 2.8d | broj priključaka | `numberOfConnectors` = samo potpun zbir Quantity; `numberOfPoints` je zaseban „Broj mesta“. | Converter unit tests; popup API poređenje i partial/zero controlled test. | Provereno. PDF ne propisuje način računanja; ova semantika je izričito potvrđena od Petra. |
| 2.8e | da li je punjač verifikovan | `verificationLabel`: true→Da, false→Ne, nedostaje→N/A. | Node unit i kontrolisani/realni popup; mutacija100 hvata gubitak poznatog False. | Provereno. |
| 2.8f | ID punjača | „ID“, pozitivan kanonizovan OCM ID. | Stvarni popup poređenje i `parse_charger_id` unit tests. | Provereno. |
| 2.9 | „Ako neki podatak nedostaje, prikažite to jasno (npr. „N/A“), umesto da polje ostane prazno.“ | `valueLabel/verificationLabel`, svi obavezni popup redovi ostaju vidljivi. | Node cases za null/undefined/prazno; Playwright controlled missing/partial, 0 nije N/A. | Provereno. |
| 2.10 | „Na stranici treba da piše koliko je punjača trenutno prikazano, npr. „Prikazano 28 punjača“.“ | `countMessage` i `#result-count`; broj je dužina prikazanog skupa, ne fiksnih 28 niti broj klastera. | Node oblici 0/1/2/5/21; Playwright poređenje sa API count i praznim skupom. | Provereno i za Cela Srbija/klastere: all-serbia.spec.js i clusters.spec.js; ukupno broj punjača ostaje API count. |
| 2.11 | „U dnu stranice navedite da podaci dolaze sa Open Charge Map servisa, uz link ka njihovom sajtu.“ | `footer.site-footer`, OCM link; dodatne atribucije OSM/GeoNames/RZS. | `real-flow.spec.js` footer linkovi; `layout.spec.js` footer u viewport-u bez praznog prostora. | Provereno. |

## Odeljak 3: svaka rečenica

| ID | Rečenica iz PDF-a | Kod / korisničko mesto | Dokaz | Status |
|---|---|---|---|---|
| 3.1 | „Aplikacija se pokreće lokalno, u okruženju koje smo koristili na vežbama.“ | MiniStack1.5.41/StackDeck, Python Lambda, DynamoDB/API/S3 u `docker-compose.yml/serverless.yml`; stvarni lokalni URL stranice. | Pravi deploy/API/S3/browser u 105/111; localhost Docker probe93. | Provereno na emulatoru, bez realnog AWS-a. |
| 3.2 | „Uz kod priložite skriptu (ili neki drugi automatizovan način) kojom se cela aplikacija, uključujući i stranicu, postavlja i pokreće bez ručnog kopiranja fajlova.“ | Preliminarni `pokreni.sh`, `upload-web.js`, concurrency hook; završna konsolidacija u fazi7. | Postoje preliminarni fresh-clone87/88/89 i početni korak pune provere105; to nije konačno prihvatanje završnog projekta. | **NIJE ZAVRŠENO — faza7**, po Petrovom nalogu. |
| 3.3 | „U README fajlu opišite, korak po korak, kako se projekat pokreće.“ | Postoji nacrt README-a; mora se ponovo proveriti posle svih proširenja. | Preliminarni postupci postoje, završni čitalac/proba još nisu izvršeni. | **NIJE ZAVRŠENO — faza7**. |
| 3.4 | „Za pristup Open Charge Map servisu potreban je besplatan API ključ, koji dobijate registracijom na njihovom sajtu.“ | Vlasnik računara pravi nalog/ključ; sync zahteva OCM_API_KEY u .env i šalje X-API-Key. | Petar je prijavio svoj ključ i200; stvarni sync13/53/105, 401/403/500 unit tests. | Pristup ključem provereno; postupak lične registracije je Petrova prijava, nije agent izvršio. |
| 3.5 | „Svako koristi svoj ključ, i on ne sme da se nalazi u kodu niti u repozitorijumu.“ | Samo lokalni .env i sync environment; reader/browser bez ključa, .serverless ignorisan. | `check-no-secrets.sh` proverava tracked/untracked/staged/history; role/env probe; E2E browser ne poziva OCM. | Proverene zaštite i odsustvo ključa u Git-u; vlasništvo ključa po Petrovoj prijavi. |

## Dodatni zahtevi ove revizije

| Zahtev | Test / dokaz | Status |
|---|---|---|
| Gornja forma, neposredni rezultati, puna mapa, vidljiv footer | layout testovi,107→111 | Provereno |
| SVG logo/markeri, bez dodatnog natpisa i usamljene tačke | layout SVG test,111 | Provereno |
| Osnovni/popup/status≥14px, sporedni≥12px, kontrast≥4.5:1 | computed style i WCAG račun u layout.spec.js | Provereno za sopstveni DOM; ne meri tekst u spoljnim rasterskim pločicama |
| Poruka o punoj adresi i start skripti za loš/nedostajući API | missing/network testovi | Provereno |
| Fetch najviše15s, bez večnog učitavanja | virtualni browserclock fastForward16s | Provereno |
| Wheel zum i native form Enter bez posebnog keydown-a | wheel test; stvarni Enter tokovi sa čekanjem API odgovora | Provereno |
| Leaflet SRI/crossorigin iz izračunatih bajtova | hash109 i browserload | Provereno i za markercluster1.5.3: hash128 i clusters.spec.js |
| Dosledno „vi“ | nova gornja traka/poruke/Pretražite; legacy podaci nisu prepravljani | Provereno sopstveni tekst |
| Slike pre/posle oba viewport-a i popup | lokalni ignorisani test-results run-ovi, putanje u104/111 | Provereno, ne ulaze uGit |

## Proširenja i preostali posao

Bolji grad je realizovan kroz2/3/5. Odobreni naredni redosled je: Cela Srbija, Grupisanje markera, Detalji.
Svako dobija unit/API/Playwright dokaz i poseban PR u radnu granu faze6, bez spajanja faze6 u main.
Faza7 završava start/README/trajnu proveru i učenje29.12; faza8 pristup predavačima/predaju/odbranu.
Petrova ručna provera nove gornje trake još nije prijavljena; ranija laptop provera važi za prethodni raspored.

Završna UI revizija: 114 puna188Python/46Node/62browser provera exit0; 119 RED za preklop zuma i naslova, 120 puni64browser/slike/tajne. Slike su u ignorisanom test-results, konkretan run naveden u dokazu120.

Konačna UI potvrda:122 exit0,64browser;121 slike bez preklopa.120 je neuspeo pokušaj, ne dokaz prolaza.

### Cela Srbija
Dugme „Cela Srbija“ šalje GET /chargers?all=true. Paginiran Scan uključuje i punjače bez town; za gradove ostaje Query TownIndex. Scan je ovde opravdan jer se traži ceo mali nacionalni keš, bez filtera; za veliku tabelu trebalo bi drugačije rešenje. Samo getChargers dobija dodatni Scan na tabeli, bez pristupa ključu ili upisu. Provere: test_all_chargers.py, all-serbia.spec.js i nezavisno poređenje API-ja sa svim Scan ID-jevima u check-api-runtime.py. Ciljani125 exit0; puni126 proveriti pre commita.

### Grupisanje markera
Leaflet.markercluster1.5.3 (MIT, https://github.com/Leaflet/Leaflet.markercluster) učitan je sa tačnim CDN URL-om, izračunatim SRI i crossorigin. Klik ili Enter na grupu približava mapu ili razdvaja poklopljene markere, pa je svaki ID dostupan. Brojač je broj punjača, ne simbola. Merenje127: u tadašnjih128zapisa nema istih koordinata; kontrolisani test proverava3ID na istom mestu. Unit test čuva njihove različite identitete kroz konverziju, API provera poredi sveID sa tabelom. Bez animacija: izbegava prelazni dupli prikaz i smanjuje pokret. Privremene slike/trace ostaju lokalni.

### Detalji punjača
„Više detalja“ u prozorčiću otvara pristupačan dijalog i šalje GET /chargers/{id} našem API-ju. getCharger čita samo GetItem sa primarnim ključem chargerId, vraća200/400/404 i bezbedan500. Posebna DetailRole ima samo GetItem na tabeli, bez Scan/Query/upisa i bez OCM ključa. Prikazuju se tip, snaga i količina svakog konektora, cena i izvor/licenca. N/A nije0; tekst je textContent, link samo http/https. Zatvaranje ili timeout prekida čekanje; Escape zatvara dijalog. Testovi: test_get_charger.py, test_details.mjs, details.spec.js, check-details-runtime.py.139/140 ciljanoGREEN; konačni puni dokaz144.

## Važeći završni dokazi faze6

**Ispravka verifikacije:** stari MiniStack Python probe pozivi nasledili su PYTHONOPTIMIZE=2,
pa njihovi assert izrazi nisu bili izvršeni. To je pronađeno na137. Njihov exit0 sam za sebe
nije dokaz tih tvrdnji. Ponovljene provere138/140 i završni144 eksplicitno postavljaju
PYTHONOPTIMIZE=0; svaki probe sada odbija optimizovan režim pre bilo kakve provere.
Python unit, Node i Playwright nisu radili u tom kontejneru i nisu pogođeni.
Za sve runtime redove2.1/2.2/2.4/3.1/3.4/3.5 sada koristiti138/140/144;
za sve vidljive zahteve2.3–2.11 koristiti ceo browserprolaz144 (desktop i telefon).
Dva automatska poziva300,02s ostaju stvarno zabeleženi u sirovim logovima19;
ponovna potvrda sadašnjeg pravila60min je138/144.
3.2 i3.3 ostaju **NIJE ZAVRŠENO — faza7**. Predaja/pristup predavača/odbrana nisu završeni.

## Ostali odeljci PDF-a: obaveze, preporuke i pravila

| Odeljak / zahtev | Kod / mesto | Dokaz | Status |
|---|---|---|---|
| 1. Web mapa punjača za Srbiju | web/ + nacionalni OCM keš | stvarni API/stranica u144 | Provereno na MiniStack-u |
| 4. Polazna struktura postoji na predmetnom Git-u; sme se menjati | Zadržana struktura i Serverless3, bin/, Docker, functions/ | početni commit50f9bfa; nema zahteva da se predlog doslovno zadrži | Informacija i dozvola, ne dodatna funkcionalnost |
| 5. Preporuka bar dve ideje | Bolji grad, Cela Srbija, Grupisanje, Detalji | test_towns/test_charger_data + nova četiri skupa unit/API/browser provera;142unit/144browser | Četiri odobrena proširenja; druge predložene ideje nisu obavezne |
| 6. Preporuka cloud servisa gde ima smisla | tri Lambda funkcije, DynamoDB Query/Scan/GetItem, API/S3/EventBridge | stvarni deploy/IAM/API144 | Provereno na lokalnom emulatoru; nije pravi AWS |
| 7. Predaja mejlom predavačima do30.12.2026 u12h | priprema u fazi8 | mejl nije poslat | **NIJE ZAVRŠENO — faza8** |
| 7. Mejl sadrži link repozitorijuma | petronije19/ev-punjaci, privatni GitHub | repozitorijum postoji; pristup predavača još nije potvrđen | **NIJE ZAVRŠENO — mejl/pristup u fazi8** |
| 7. Mejl navodi samostalni rad ili oba imena | Petar Popović, samostalno (README) | Petrova potvrda, nije još poslat mejl | **NIJE ZAVRŠENO — faza8** |
| 7. Izmene dozvoljene do početka odbrane | pravilo predaje | nije test softvera | Važeće pravilo |
| 8. Usmena odbrana30.12 uživo na fakultetu, vreme/učionica naknadno | Petar brani; učenje29.12 | termin iz PDF-a; tačno vreme/učionica još nisu potvrđeni ovim radom | **NIJE ZAVRŠENO** |
| 8. Sopstveni računar i pokretanje od početka | konačna proba faza7 i stvarna odbrana | postoje preliminarni fresh-clone87/88, ne završni dokaz svih proširenja | **NIJE ZAVRŠENO — faze7/8** |
| 8. Ako je par, oba studenta prisutna | samostalan rad | Petrova potvrda | Nije primenljivo |

142 je sačuvani neuspeh jednog mobilnog browser testa (79/80), ne konačan prolaz;
143 popravka prostora za spiderfy markere prolazi36ciljanih.144 je završni browser/runtime dokaz.
Python207/Node49 u142 su prošli; posle toga promenjene su samo popup margine/visina.
