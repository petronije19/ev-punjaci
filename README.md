# EV punjači u Srbiji

Petar Popović — samostalan projekat, MATF, Razvoj aplikacija u oblaku, 2026/2027.
[Originalni zadatak](projekat.pdf) · [Tabela zahteva i provera](docs/ZADATAK.md).

Aplikacija prikazuje punjače za električna vozila na mapi Srbije. Pretraga prihvata
latinicu, ćirilicu, različita velika slova i razmake. Klik na marker prikazuje naziv,
adresu, izvorni grad, poštanski broj, broj priključaka, verifikaciju i ID. Nedostajući
podaci imaju oznaku N/A. Brojač prikazuje broj punjača, uključujući članove grupa.
Na dnu je link ka Open Charge Map, izvoru podataka.

## Arhitektura

Sve se izvršava lokalno na MiniStack 1.5.41; pravi AWS nalog nije potreban.
StackDeck je lokalna konzola za pregled resursa. Node i Python rade u Docker-u.

```mermaid
flowchart LR
  E[EventBridge: raspored] --> S[Lambda: syncChargers]
  S --> O[Open Charge Map]
  S --> D[(DynamoDB: chargers-local)]
  B[Pregledač] --> W[S3: statička stranica]
  B --> A[API Gateway: HTTP API]
  A --> Q[Lambda: getChargers / getCharger]
  Q --> D
```

EventBridge je vremenski raspored, Lambda izvršava funkcije, a DynamoDB čuva keš
(podatke preuzete ranije). API Gateway izlaže naš HTTP API. S3 čuva HTML, CSS i
JavaScript. Pregledač nikada ne traži OCM ključ i ne poziva OCM API.

## Preduslovi

- Linux sa Bash-om, Git-om i GNU coreutils (`timeout`, `sha256sum`). Na Windows-u koristite WSL2 sa Docker integracijom.
- Pokrenut Docker sa Compose v2 dodatkom: `docker info` i `docker compose version` moraju uspeti.
- Slobodni portovi 4566 (MiniStack) i 4577 (StackDeck).
- Internet za Docker slike, npm pakete, Open Charge Map, Leaflet CDN i OSM pločice.
- Chrome ili Firefox. Za testove je odobren Playwright 1.66.0 sa zvaničnom Docker slikom iste verzije i zaključanim digestom.

Ne instalirajte Node ili Python na svoj računar. Docker preuzima potrebne verzije.
Prvi start može trajati duže zbog preuzimanja slika; obezbedite slobodan prostor za njih.
Nativni macOS i Windows izvan WSL-a nisu provereni.

## Preuzimanje i API ključ

Dok završni PR nije spojen, proverena verzija je u grani `feature/startup-final-review`.
Posle spajanja može se koristiti `--branch main` umesto nje.

1. Preuzmite repozitorijum. Za privatni repozitorijum prijavite se svojim GitHub nalogom koji ima pristup.

   ```sh
   git clone --branch feature/startup-final-review https://github.com/petronije19/ev-punjaci.git
   cd ev-punjaci
   cp .env.example .env
   ```

2. Registrujte se na [Open Charge Map](https://openchargemap.org/), otvorite profil i odeljak za aplikacije/API ključeve i napravite svoju aplikaciju.
   [Uputstvo za API](https://openchargemap.org/site/develop/api) sadrži aktuelan postupak.
3. U lokalnom editoru otvorite `.env` i zamenite `your-key-here` svojim ključem u redu `OCM_API_KEY=...`.
   Postojeći `.env` ne prepisujte. Ne šaljite ključ u poruci, ne stavljajte ga u README ili Git.

`.env`, `.serverless/` i `node_modules/` su ignorisani. Serverless tokom deploy-a kopira
ključ u lokalne generisane datoteke u `.serverless/`: ne šaljite taj folder uz projekat.
Skripta proverava popunjenost i odsustvo ključa iz Git-a bez prikazivanja vrednosti.

## Jedna komanda za pokretanje

```sh
bash pokreni.sh
```

Skripta proverava Docker, Compose, portove i ključ, čeka spremnost servisa, instalira
pakete iz `package-lock.json` kada se promeni manifest ili nema prethodne uspešne instalacije,
postavlja resurse, podešava jednog sync izvršioca, odmah popunjava tabelu i postavlja sajt.
Svaki duži korak ima vremensko ograničenje i poruku za oporavak; Ctrl+C prekida rad.
Ako ručno oštetite `node_modules`, uklonite `node_modules/.install.sha256` i ponovite start.

Na kraju kopirajte **celu ispisanu http adresu**, uključujući `/index.html?api=...`,
u pregledač. API ID se menja kada se emulator ponovo napravi. Goli koren bucket-a
u ovoj verziji MiniStack-a prikazuje spisak fajlova. Adresu ponovo dobijate komandom:

```sh
./bin/npm run url
```

Konzola je na http://localhost:4577, emulator na http://localhost:4566.
Ponovljeni `bash pokreni.sh` zadržava podatke dok kontejner radi i ponovo postavlja aplikaciju.

## Provera

```sh
bash scripts/proveri.sh
```

Ova komanda obuhvata pokretanje, izgradnju test slike, sve Python i Node testove,
stvarne runtime provere tabele/rasporeda/dozvola/API-ja/S3, testove u pregledaču na
računaru i telefonu, pa proveru ključa kroz sve lokalne Git grane i celu istoriju.
Ne zavisi od razvojnih dnevnika. Izlaz i završni kod čuva u `test-results/checks/`.
Slike i tragovi neuspelih browser testova su u `test-results/`, HTML izveštaji u
`playwright-report/`; svi ostaju lokalni. Testovi koriste lokalnu zamenu za OSM
pločice, a stvarne API podatke porede dinamički, bez fiksnog broja punjača.

Za odvojene provere:

```sh
docker compose --profile test build test
docker compose --profile test run --rm test
./bin/npm test
bash scripts/e2e.sh
bash scripts/check-no-secrets.sh
```

Ručna provera: otvorite ispisanu adresu, potražite `Beograd`, ` БЕОГРАД ` i `Zemun`
(isti kanonski grad), zatim `Novi Sad`. Proverite marker i „Više detalja“, dugme
„Cela Srbija“, uvećanje grupe i rad tastaturom. `Palilula` traži da odaberete Beograd
ili Niš; nepoznat grad prikazuje nulu. Proverite i uzak prozor/telefon.

## Interval i odbrana

Podrazumevani raspored je 60 minuta. Za demonstraciju na 5 minuta:

```sh
bash pokreni.sh --odbrana
```

Za vraćanje na 60 minuta, bez nasleđenog podešavanja:

```sh
SYNC_INTERVAL_MINUTES=60 bash pokreni.sh
```

Drugi pozitivan ceo broj: `SYNC_INTERVAL_MINUTES=30 bash pokreni.sh`.
Neispravan interval prekida deploy. Prva sinhronizacija se uvek poziva odmah,
jer raspored ne garantuje poziv pri deploy-u. Svaki CLI invoke ima eksplicitan
`--data '{}'` da ne bi čekao nezatvoren standardni ulaz.

```sh
./bin/npm run invoke -- syncChargers --data '{}'
./bin/npm run logs -- syncChargers
```

## Gašenje i pokretanje od nule

```sh
docker compose down
bash pokreni.sh
```

MiniStack čuva stanje samo u memoriji: gašenje/rekreiranje kontejnera briše lokalne
resurse i keš. Start ih ponovo pravi. Paketi i lokalni `.env` ostaju na disku.
Za probu iz drugog foldera prvo ugasite ovaj projekat, napravite nov klon,
napravite lokalni `.env` i pratite iste korake. Fiksni portovi dozvoljavaju jedno okruženje.

## Česti problemi

| Simptom | Postupak |
|---|---|
| Docker nije dostupan | Pokrenite Docker; proverite `docker info` i dozvole korisnika za Docker. |
| Compose komanda ne postoji | Instalirajte Docker Compose v2 dodatak. |
| Port 4566/4577 je zauzet | Proverite `docker ps`. Za prethodno kursno okruženje: `docker compose -p hello-lambda down`; ne gasite nepovezane projekte naslepo. |
| `.env` nije popunjen | Lokalno upišite svoj ključ, bez ispisa vrednosti. |
| Prva sinhronizacija pada | Proverite internet, ključ i `./bin/npm run logs -- syncChargers`; stari keš ostaje pri neuspehu pre upisa. |
| Isteklo vremensko ograničenje | Poruka imenuje korak. Proverite internet, prostor i `docker compose logs --tail=80`, pa ponovite start/proveru. |
| Stranica prazna ili stari API | Uzmite novu **punu** adresu pomoću `./bin/npm run url`. |
| Mapa nije učitana | Proverite internet i dostupnost CDN-a; osvežite stranicu. |
| Terminal ne razrešava `*.localhost` | U pregledaču koristite punu adresu; runtime probe koriste `localhost:4566` sa odgovarajućim Host zaglavljem. |
| Git prijavljuje pristup odbijen | Vlasnik mora dodati nalog kao saradnika ili omogućiti pristup repozitorijumu. |

## Proširenja i granice

- **Bolji grad:** normalizacija pisama i dijakritika, aliasi i gradske opštine; upotrebljiv izvorni tekst ima prednost. Inače najbliže referentno sedište do 15 km, uz vidljivu oznaku procene. Izvorni grad se čuva u popup-u. Najbliže sedište nije dokaz administrativne pripadnosti: Brestovac može dobiti Doljevac umesto Leskovca; nema izuzetaka po ID-ju.
- **Cela Srbija:** paginiran Scan čita ceo mali nacionalni keš, uključujući nepoznate gradove. Pretraga grada koristi Query na `TownIndex`; veliki produkcioni skup zahtevao bi drugačiji pristup.
- **Grupisanje:** Leaflet.markercluster 1.5.3; broj predstavlja sve punjače, a klik/Enter približava ili razdvaja poklopljene markere. Animacije su isključene radi stabilnih markera/prozorčića i manjeg pokreta.
- **Detalji:** `GET /chargers/{id}` koristi GetItem. Dijalog prikazuje konektore, snagu, cenu i izvor/licencu; nepoznato je N/A. Zatvaranje ili timeout prekida čekanje.

`NumberOfPoints` označava mesta, a broj priključaka je samo potpun zbir poznatih
`Connections[].Quantity`. Nula i „Ne“ se čuvaju; nedostajuće nije isto što i negativno.
Verifikacija ne govori da li je punjač trenutno slobodan. OCM podatke unose korisnici.
Ne garantuje se potpuna pokrivenost ili stanje uživo.

Jedan OCM zahtev po sinhronizaciji: RS, `maxresults=10000`, `compact=false`, ključ u
`X-API-Key` zaglavlju. Prazan/neispravan odgovor, dostignut limit, više od 20% loših
redova ili pad ciljnog broja veći od 20% odbijaju import pre upisa. Poznat ID lošeg
reda štiti stari zapis. Duplikati se biraju deterministički: validan red, najnoviji
validan UTC datum, pa najmanji kanonski JSON. Svi upisi prethode brisanju odsutnih.

Nema transakcije ni automatskog rollback-a. Ako upis delimično uspe, a brisanje padne,
sledeći Scan može izgledati kao prevelik pad (100 starih + 100 novih → 200; retry 100
izgleda kao pad 50%). Ne brišite tabelu i ne isključujte zaštitu da biste sakrili grešku.
Sačuvajte lokalni izvoz i logove pre gašenja, privremeno isključite pravilo u StackDeck-u,
proverite izvor i ID-jeve; tek posle pregledanog plana ručno ispravite konkretne zapise
na emulatoru, proverite ceo sadržaj i vratite raspored. Ponavljanje malog odgovora samo
po sebi ne dokazuje legitiman pad. Za predaju/odbranu dozvoljeno je namerno krenuti od nule.

Sync ima Scan/BatchWriteItem, list API Query/Scan, a detail API samo GetItem. Reader
funkcije nemaju ključ. S3 javno dopušta samo čitanje web objekata; CORS ograničava
čitanje iz pregledača na naše poreklo, ali nije autentikacija. MiniStack provera
konfiguracije nije dokaz stvarnog AWS IAM enforcement-a. Lokalni concurrency workaround
postavlja i izričito proverava vrednost 1. Runtime provere rade i uz Python optimize=2.

npm audit prijavljuje 14 razvojnih ranjivosti (5 kritičnih), pretežno kroz zaključani
Serverless v3 i lokalni dodatak. Ovi npm paketi ne ulaze u Python Lambda ZIP ni u
statičke web fajlove. To ne uklanja rizik za razvojni alat; ne koristite nepoverljive
projekte/arhive. Nisu rađena nasilna ažuriranja ili prelazak na Serverless v4.

## Poreklo i licence

Polazni materijal je [MATF PROJEKAT](https://github.com/filhebriv/matf26-materijali/tree/main/PROJEKAT),
commit `507f17f85d5eb806966299da4a2c1cf2ed29a3dd`, preuzet 26.12.2026; `07/07-shop`
je referenca za stil. U korenu tada preuzetog materijala nije pronađen LICENSE;
ne tvrdi se da ima određenu otvorenu licencu. Nije kopirano rešenje drugog studenta.

[Leaflet 1.9.4](https://github.com/Leaflet/Leaflet/blob/v1.9.4/LICENSE) je BSD-2-Clause,
[Leaflet.markercluster 1.5.3](https://github.com/Leaflet/Leaflet.markercluster/blob/v1.5.3/MIT-LICENCE.txt)
je MIT. CDN resursi imaju izračunat SRI (provera integriteta bajtova) i `crossorigin`.
OSM pločice i atribucija: [OpenStreetMap](https://www.openstreetmap.org/copyright).
OCM i svaki dobavljač zadržavaju svoje uslove/licencu; izvor je naveden na stranici i u detaljima.

Statička referenca `functions/town_reference.json` sadrži 167 tačaka za 145 kanonskih
sedišta, iz [GeoNames RS](https://download.geonames.org/export/dump/RS.zip), CC BY 4.0,
upoređenih sa [RZS spiskom](https://data.gov.rs/sr/datasets/opshtine-i-gradovi/),
Srpska licenca za otvorene podatke (preuzeto 26.12.2026). Od 204 reda, 175 je povezano
u obuhvatu RS izvoza, 29 je van njega; lista nije administrativni poligon niti popis
svih prostornih jedinica. Atribucije su i na stranici.

Predaja je mejlom predavačima do 30.12.2026. u 12h: link repozitorijuma i podatak da
Petar Popović radi samostalno. Proverite njihov pristup privatnom repozitorijumu.
Odbrana je 30.12, uživo na fakultetu, na sopstvenom laptopu sa pokretanjem od početka;
vreme i učionicu proverite u obaveštenju predmeta.
