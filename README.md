# EV punjači u Srbiji

Petar Popović, samostalan projekat iz predmeta Razvoj aplikacija u oblaku.
Rok: 30.12.2026. u 12h. Zahtevi: [projekat.pdf](projekat.pdf).

Stranica prikazuje sačuvane punjače po gradu. EventBridge periodično pokreće
Python Lambda funkciju koja preuzima Open Charge Map podatke u DynamoDB.
Browser preuzima stranicu iz S3 i čita naš HTTP API; ne preuzima podatke direktno iz OCM-a.
Sve radi na lokalnom MiniStack-u, bez pravog AWS naloga.

## Preduslovi i prvo pokretanje

Potrebni su Git i Docker sa Compose. Node i Python nisu potrebni na računaru za pokretanje aplikacije.
Potrebna je internet veza za prvo preuzimanje paketa, OCM i spoljne Leaflet/OSM resurse.
Za stranicu koristite Chrome ili Firefox.

Osnovna aplikacija i Playwright provere su u main-u:

```sh
git clone --branch main https://github.com/petronije19/ev-punjaci.git
cd ev-punjaci
test -f .env || cp .env.example .env
```

Vlasnik računara sam upisuje OCM_API_KEY u lokalni .env. Postojeći .env ne prepisujte.
Ključ se dobija na Open Charge Map: My profile → My apps → Register an Application.
Potom je dovoljna jedna komanda:

```sh
bash pokreni.sh
```

Skripta proverava Docker i tajne, podiže MiniStack/StackDeck, instalira zaključane npm pakete,
deployuje resurse, postavlja konkurentnost jednog sync pisca, jednom odmah popunjava tabelu
i postavlja sve web fajlove sa odgovarajućim ContentType. Na kraju ispisuje punu adresu za browser.
Može se ponoviti bez ručnog kopiranja ili resetovanja podataka.
Provereno iz svežeg GitHub klona a91de72, dva puta zaredom (dokazi87/88), sa čistim Git stanjem89.

MiniStack: localhost:4566. StackDeck konzola: http://localhost:4577.
Stanje emulatora je u memoriji: docker compose down ga briše; posle restarta ponovite pokreni.sh.
API dobija novi ID posle restarta; novu punu adresu možete dobiti bez ponovnog upload-a:

```sh
./bin/npm run url
```

Adresa namerno sadrži /index.html?api=... jer ovaj MiniStack na korenu bucket-a vraća REST spisak fajlova.
Terminalski DNS za *.localhost može izostati; skripte koriste localhost sa Host zaglavljem.

## Provera stranice

- Otvaranje učitava Beograd. Broj se poredi sa tekućim API odgovorom.
- U polje Grad upišite Zemun ili Београд, pritisnite Enter ili Pretražite: isti rezultat, naslov Beograd.
- Kliknite marker: naziv, adresa, izvorni grad, poštanski broj, priključci, mesta, verifikacija i ID.
- Grad iz izvora ostaje u prozorčiću; koordinatno određen grad je posebno označen.
- Palilula traži Beograd ili Niš. Nepostojeći grad daje 0 i poruku da nema rezultata.
- Tab vodi do kontrola i markera; Enter ili razmak otvara fokusirani marker. Stranica radi i na telefonu.

Priključci su zbir samo kada su svi Quantity poznati; inače N/A. NumberOfPoints je zaseban broj mesta.
False se prikazuje kao Ne, a 0 kao 0. Verifikacija ne govori da li je punjač trenutno slobodan.
Podaci iz izvora prikazuju se kroz textContent; link izvora nastaje samo za http:// i https://.
Sporiji prethodni odgovor ne može prepisati novu pretragu.

## Testovi i radne provere

```sh
docker compose --profile test build test
docker compose --profile test run --rm test
./bin/npm test
bash scripts/proveri.sh
```

Playwright1.66.0 je tačno zaključan u devDependencies i lockfile-u, uz zvanični Dockerimage
isteverzije1.66.0-noble i digest. Na host se ništa ne instalira. Dva projekta su računar i telefon.
Browser deli mrežni prostor MiniStack-a: iste S3/API *.localhost adrese i istoCORS poreklo
kao u korisnikovom browseru. webServer pokreće samo zasebnu stranicu za negativan CORS test.

Cela provera i čuvanje izlaza:
```sh
bash scripts/proveri.sh
```
Samo browser testovi nad već postavljenom aplikacijom: bash scripts/e2e.sh.
Testovi koriste role/label lokatore i assertion čekanje, bez test-retries/skip/only/waitForTimeout.
PločiceOSM se ispunjavaju lokalnom slikom, a browserOCMpozivi su zabranjeni.
Stvarni rezultati porede se sa tekućim API odgovorom, bez fiksnog broja punjača.
Kontrolisani odgovori posebno proveravaju500, stariji spori odgovor, N/A/0/Ne i HTMLnapad.
Failuretrace/screenshot i HTMLizveštaj ostaju u ignorisanim test-results/<runID> i playwright-report/<runID>.
Svaki poziv čuva svoj direktorijum, pa kasniji uspeh ne briše trag prethodnog pada.
Privremene CDP browser skripte su zamenjene Playwright-om i uklonjene.
Tri privremene mutacije99/100/101 su detektovane; kod je vraćen bajt-po-bajt (hash98),
puni prolaz102 je sačuvan. Pretraga je sada u gornjoj traci, sa rezultatima odmah ispod i mapom pune širine.

Start skripta i ovaj README su preliminarno provereni, ali završni acceptance ostaje
**nije završeno do faze7**, prema Petrovom nalogu.

## Osvežavanje, dozvole i ključ

Podrazumevani interval je 60 minuta. Menja se jednim podešavanjem:

```sh
SYNC_INTERVAL_MINUTES=5 ./bin/npm run deploy
# Povratak na 60 minuta:
./bin/npm run deploy
./bin/npm run logs -- syncChargers
```

Samo pozitivan ceo broj je dozvoljen. Konfiguracija daje rate(1 minute), a za veće vrednosti minutes;
neispravna vrednost prekida pre deploy-a. Proverene su vrednosti 1, 5 i 60 na MiniStack-u.
Raniji dokaz 19 čuva dva prava automatska poziva na 5 minuta, razmak 300,02 sekunde.

Jedan OCM zahtev koristi RS/maxresults10000/compact=false i X-API-Key zaglavlje.
Compact=false daje nazive konektora i izvora za 128/128 lokacija u proverenom snimku, bez drugog
referentnog zahteva. Bar jednu snagu ima 123 lokacije, sve snage 122; gradovi i Quantity su isti
kao u compact=true. To je merenje snimka, ne garancija buduće potpunosti.
Greška, prazno, dostignut limit, više od 20% loših redova ili pad očekivanog broja veći od 20%
odbijaju ceo uvoz pre upisa. Tačno 20% prolazi. Poznati ID lošeg reda štiti stari zapis.
Deterministični duplikati: validan red, najnoviji validan UTC datum, najmanji kanonski JSON.
Paginirani Scan prethodi svim upisima; brisanje odsutnih ID-jeva počinje tek kada svi upisi uspeju.
Nema __sync_state__ zapisa i nema atomskog rollback-a.

Sync ima samo Scan/BatchWriteItem na tabeli; API samo Query na TownIndex i nema OCM ključ.
S3 bucket policy javno dozvoljava samo GetObject nad web objektima. Ovo je proverena konfiguracija;
MiniStack ne predstavlja dokaz potpune AWS IAM izolacije. CORS dozvoljava GET našem S3 poreklu,
a nije autentikacija. bin/npm posle deploy-a postavlja i proverava reservedConcurrency=1,
jer lokalni CloudFormation nije primenio to svojstvo.
.env, .serverless i node_modules ostaju ignorisani. .serverless sadrži upakovan ključ i ne ide u dokaze/predaju.
Pre svakog commita: bash scripts/check-no-secrets.sh. Bezbedni logovi razlikuju HTTP status, timeout,
mrežnu grešku i neispravan JSON, bez sirovih poruka/zaglavlja. Postojeći root logger se koristi bez dupliranja.

## Veliki pad broja punjača i oporavak

Ako izvor vrati više od20% manje od ciljnog broja prema Scan stanju tabele,
uvoz ne menja tabelu. Ponovljeni isti mali odgovor sam ne znači da je pad legitiman i ne spušta prag.

1. Sačuvaj logove i kompletan izvoz tabele kao lokalnu rezervnu kopiju bez ključa. Zabeleži stare i nove
   ID-jeve, broj preskočenih i duplikata, status izvora i vreme. Ne prepisuj .env.
2. Privremeno onemogući automatsku sinhronizaciju kroz EventBridge disable_rule(Name="ev-chargers-local-sync") na localhost:4566;
   ne zaustavljaj/resetuj MiniStack pre rezervne kopije jer stanje emulatora živi u memoriji.
3. Nezavisno proveri izvor i tačno koji ID-jevi nedostaju; pregledaj novo merenje i ranije uspešne logove.
   Ako pad nije objašnjen, sačuvaj postojeće podatke i zaustavi dalje pokušaje. Nemoj automatski povećavati
   dozvoljeni pad, isključivati zaštitu ili brisati celu tabelu.
4. Ako je veliki pad zaista potvrđen, Petar posebno odobrava pregledan spisak uklanjanja. Nad sačuvanom
   kopijom i trenutnim odgovorom proveri da ne uklanjaš postojeće poznate ID-jeve loših redova. Tek tada
   se ti konkretni odsutni ID-jevi ručno uklanjaju u lokalnom okruženju, pa se kontrolisano ponovi sync.
   Ovo nije automatski izuzetak od20% pravila. Administrativni pristup je samo lokalni emulator; runtime IAM se ne proširuje radi oporavka.
5. Potvrdi sadržaj i broj tabele i tek onda vrati raspored. Zabeleži proveru i razlog ručne intervencije.

Bez posebnog broja poslednjeg uspeha, delimična greška može zahtevati isti postupak i kada nema pravog
pada izvora. Primer:100 starih ID-jeva,100 novih upisanih, brisanje zakaže→tabela200; retry sa100 izgleda
kao pad50%. Ovo ograničenje pokazano je Petru pre izmene plana; dokaz je
[proračun delimične greške](work/evidence/2026-12-26-22-scan-baseline-counterexample.txt).
Nema obećanja automatskog rollback-a ili da svaki ponovni poziv sam popravlja sve.

## Referentni gradovi

Statička lista sadrži167 tačaka za145 kanonskih sedišta, izvedenih iz
[GeoNames RS](https://download.geonames.org/export/dump/RS.zip), CC BY4.0, i upoređenih sa
[RZS šifarnikom opština i gradova](https://data.gov.rs/sr/datasets/opshtine-i-gradovi/), Srpska licenca za
Otvorene podatke; preuzeto26.12.2026. Izvori i promene jasno su navedeni u podacima i
[poređenju celog spiska](work/municipal-reference-review.md).
Od204 zvanična teritorijalna reda,175 je povezano u obuhvatu GeoNames RS izvoza,29 je van tog izvoza.
Zbirni gradovi i gradske opštine nisu novi nezavisni gradovi; neka veza koristi roditeljski centar.
Ne tvrdi se da lista sadrži sve zvanične prostorne jedinice ili administrativne granice.

Futog/Sremčica i pregledana pridružena naselja imaju kanonski roditeljski grad. Niške opštine imaju aliase;
Palilula bez gradskog određenja razrešava se koordinatama između Niša i Beograda. Izvorni Town se čuva.
Tekst ima prednost; bez upotrebljivog teksta koordinatni fallback važi do15km uključivo. Poreklo i udaljenost
čuvaju se uz zapis. [Ponovljeno merenje prikazuje samo promene, nepoznate i neslaganja](work/municipal-remeasurement.md).
GeoNames/RZS atribucija će stajati i na aplikativnoj stranici. Koordinatni grad je procena, ne potvrđena pripadnost.



## Ograničenja grada

Najbliže sedište nije potvrda opštine. Ledi MS Brestovac dobija Doljevac na 7,11 km, dok zvanični
izvori naselje Brestovac svrstavaju u Leskovac, čiji je centar 17,46 km daleko.
[Izvori i granice dokaza](work/geography-limitations.md). Tekst ima prednost: punjač sa tekstom Zlatibor
traži se pod Zlatiborom, a obližnji bez grada može biti pod Čajetinom. Prag ostaje 15 km, bez izuzetaka po ID-ju.

## Poreklo i rad na projektu

Polazni materijal: [MATF, PROJEKAT](https://github.com/filhebriv/matf26-materijali/tree/main/PROJEKAT),
commit `507f17f85d5eb806966299da4a2c1cf2ed29a3dd`, preuzet 26.12.2026. Kursni primer
`07/07-shop` koristi se kao referenca za stil. U korenu preuzetog repozitorijuma nije pronađen LICENSE;
ovde se ne tvrdi da materijal ima neku određenu otvorenu licencu. Naknadno preuzet kod beleži se posebno.
Petar Popović radi samostalno; stvarna AI pomoć i njegove provere beleže se u lokalnom, nepraćenom docs/AI_USAGE.md.

Razvojna napomena: Docker u ovom sandbox-u ne vidi sadržaj njegovog /tmp kroz bindmount.
Sveže klonove za ovu proveru pravili smo u ignorisanom work/.local, koji Docker vidi, i uklonili ih
posle provere. To nije promena zavisnosti ili prelazak na npm install; npm ci ostaje zaključan.

### Cela Srbija
Dugme „Cela Srbija“ šalje GET /chargers?all=true. Paginiran Scan uključuje i punjače bez town; za gradove ostaje Query TownIndex. Scan je ovde opravdan jer se traži ceo mali nacionalni keš, bez filtera; za veliku tabelu trebalo bi drugačije rešenje. Samo getChargers dobija dodatni Scan na tabeli, bez pristupa ključu ili upisu. Provere: test_all_chargers.py, all-serbia.spec.js i nezavisno poređenje API-ja sa svim Scan ID-jevima u check-api-runtime.py. Ciljani125 exit0; puni126 proveriti pre commita.

### Grupisanje markera
Leaflet.markercluster1.5.3 (MIT, https://github.com/Leaflet/Leaflet.markercluster) učitan je sa tačnim CDN URL-om, izračunatim SRI i crossorigin. Klik ili Enter na grupu približava mapu ili razdvaja poklopljene markere, pa je svaki ID dostupan. Brojač je broj punjača, ne simbola. Merenje127: u tadašnjih128zapisa nema istih koordinata; kontrolisani test proverava3ID na istom mestu. Unit test čuva njihove različite identitete kroz konverziju, API provera poredi sveID sa tabelom. Bez animacija: izbegava prelazni dupli prikaz i smanjuje pokret. Privremene slike/trace ostaju lokalni.

### Detalji punjača
„Više detalja“ u prozorčiću otvara pristupačan dijalog i šalje GET /chargers/{id} našem API-ju. getCharger čita samo GetItem sa primarnim ključem chargerId, vraća200/400/404 i bezbedan500. Posebna DetailRole ima samo GetItem na tabeli, bez Scan/Query/upisa i bez OCM ključa. Prikazuju se tip, snaga i količina svakog konektora, cena i izvor/licenca. N/A nije0; tekst je textContent, link samo http/https. Zatvaranje ili timeout prekida čekanje; Escape zatvara dijalog. Testovi: test_get_charger.py, test_details.mjs, details.spec.js, check-details-runtime.py.139/140 ciljanoGREEN; konačni puni dokaz144.

MiniStack postavlja PYTHONOPTIMIZE=2; runtime provere zato izričito koriste -e PYTHONOPTIMIZE=0 i same prekidaju ako su assert tvrdnje isključene. Ispravljeni dokazi138/140/144 zamenjuju ranije runtime tvrdnje, uz očuvane stare logove.
