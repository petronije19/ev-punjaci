# Projekat: EV punjači u Srbiji

**Stanje 26.12.2026:** polazna struktura je postavljena i početno okruženje provereno; aplikacija još nije
implementirana. Petar je odobrio plan i prihvatio izmene posle delimičnog Claude chat pregleda u [work/plan.md](work/plan.md), a dokazi i otvorene provere
su u [work/HANDOFF.md](work/HANDOFF.md). `.env` je već napravljen iz šablona: vlasnik računara sam upisuje
ključ, bez ponovnog kopiranja šablona preko svog fajla i bez slanja ključa agentu.

Ovaj repozitorijum sadrži polaznu strukturu za projekat iz predmeta. Projekat se radi samostalno, na osnovu
zadatka opisanog u dokumentu [projekat.pdf](projekat.pdf), sa kojim je potrebno upoznati se pre početka
rada.

Zadatak je izrada web aplikacije koja na interaktivnoj mapi prikazuje punjače za električna vozila u Srbiji.
Podaci se preuzimaju sa javnog servisa [Open Charge Map](https://openchargemap.org) (OCM). Aplikacija se
sastoji iz tri dela:

1. Lambda funkcija koja se pokreće automatski, u redovnim vremenskim razmacima, preuzima podatke sa OCM-a i
   upisuje ih u DynamoDB tabelu;
2. Lambda funkcija, dostupna preko API Gateway-a, koja iz tabele vraća punjače u zadatom gradu;
3. web stranica, postavljena u S3 bucket, koja punjače prikazuje na mapi.

Aplikacija se pokreće lokalno, na emulatoru **[MiniStack](https://github.com/ministackorg/ministack)**, u
istom okruženju koje je korišćeno na vežbama. Pravi AWS nalog nije potreban.

![Arhitektura projekta](docs/architecture.png)

## Sadržaj repozitorijuma

```
├── bin/          pomoćne skripte: node, npm i sls se pokreću u Docker-u, pa Node ne morate da instalirate
├── docs/         šema arhitekture i primer odgovora OCM API-ja (ocm-primer.json)
├── functions/    kod Lambda funkcija (Python)
├── scripts/      skripta za postavljanje stranice u S3 bucket (npm run upload)
├── web/          web stranica (HTML, CSS, JavaScript)
├── serverless.yml       opis svega što se deployuje: Lambde, tabela, bucket, dozvole
├── docker-compose.yml   MiniStack (localhost:4566) i StackDeck (localhost:4577)
├── package.json         Serverless Framework i npm skripte
└── .env.example         šablon za .env sa vašim OCM API ključem
```

Okruženje (`bin/`, `docker-compose.yml`, `package.json`) je spremno. U `serverless.yml`, `functions/`,
`web/` i `scripts/` data je polazna osnova, a svako mesto koje treba dopuniti obeleženo je komentarom `TODO`.

## Šta vam treba

- **Docker** sa Compose v2 (`docker compose version` treba da radi)
  - macOS / Windows: [Docker Desktop](https://www.docker.com/products/docker-desktop/)
  - Linux: Docker Engine i paket `docker-compose-plugin`
- **Chrome ili Firefox**. Adrese tipa `*.localhost` (stranica i API) Safari ne otvara.
- **OCM API ključ** (besplatan, vidi dole)

Node.js, npm, Python, AWS CLI i AWS nalog **ne trebaju**: sve radi u kontejnerima.

## Prvo pokretanje

1. **Pokrenite MiniStack i StackDeck:**

   ```sh
   docker compose up -d
   ```

   StackDeck, web konzola koja liči na AWS Console, je na http://localhost:4577. Tu vidite tabele, Lambde,
   bucket-e i logove.

2. **Instalirajte npm pakete** (Serverless Framework i plugin za MiniStack). Na Windows-u pišite `bin\npm`
   umesto `./bin/npm`.

   ```sh
   ./bin/npm install
   ```

   Pri proveri 26.12.2026. instalacija je prijavila zastarele pakete i 14 ranjivosti. Njihova konkretna
   izloženost još nije analizirana; nalaz je u `work/ISSUES_LOG.md`. **Ne pokrećite** `npm audit fix --force`
   niti menjajte zadate verzije bez odobrenja.

3. **Napravite OCM API ključ i upišite ga u `.env`:**

   1. Registrujte se na https://openchargemap.org (gore desno *Sign In*).
   2. *My Profile* → *My Apps* → *Register an application*, i kopirajte ključ.
   3. Napravite `.env` iz šablona i upišite ključ umesto `your-key-here`:

      ```sh
      cp .env.example .env
      ```

   `.env` je u `.gitignore`: **ključ nikad ne ide u git**, niti u kod.

4. **Ključ proveravamo tek kroz sinhronizaciju**, kada ta funkcija bude implementirana. Slanje će koristiti
   `X-API-Key` zaglavlje, bez ključa u URL-u ili istoriji terminala. Do tada je `docs/ocm-primer.json`
   primer za razumevanje podataka, a ne dokaz uspešnog pristupa vašim ključem.

5. **Deploy:**

   ```sh
   ./bin/npm run deploy
   ```

   Dok je `serverless.yml` skoro prazan, ovo napravi samo prazan stack. Kako budete dodavali tabelu, Lambde
   i bucket, isti deploy ih pravi.

6. **Stranica:** dok `npm run upload` ne bude napravljen, otvorite `web/index.html` direktno iz foldera
   (dupli klik). Mapa i pretraga se vide, ali pretraga samo ispiše `TODO`.

## Komande

| Komanda | Šta radi |
|---|---|
| `docker compose up -d` / `docker compose down` | Pokreće / zaustavlja MiniStack i StackDeck |
| `./bin/npm run deploy` | Deployuje sve iz `serverless.yml` |
| `./bin/npm run invoke -- <funkcija>` | Ručno pokreće Lambdu, npr. `./bin/npm run invoke -- syncChargers` |
| `./bin/npm run logs -- <funkcija>` | Šta je Lambda ispisala (`print`) u poslednjih 10 minuta |
| `./bin/npm run url` | Adrese API-ja, u obliku koji radi sa MiniStack-om |
| `./bin/npm run upload` | Postavlja `web/` u S3 bucket (`scripts/upload-web.js`) |
| `./bin/npm run info` | Šta je deployovano |
| `docker compose down` pa `up -d` | Sve iz početka. (`npm run remove` sa MiniStack-om javlja `UnknownError`, pa ga ne koristite) |

Adrese u terminalu pišite pod navodnicima: u zsh-u (macOS) `?` bez navodnika pravi grešku.

```sh
curl "http://<id>.execute-api.localhost:4566/chargers?town=Beograd"
```

## `node`, `npm`, `npx` i `sls` bez instaliranja Node-a

Skripte u `bin/` pokreću komandu u `node` kontejneru. Možete ih aktivirati jednom po terminalu, **iz foldera
projekta**, pa onda kucati samo `npm ...`:

| Shell | Aktiviranje | Poništavanje |
|---|---|---|
| macOS / Linux (bash, zsh) | `source bin/activate` | `deactivate_node` |
| Windows PowerShell | `.\bin\activate.ps1` | zatvorite prozor |
| Windows cmd.exe | `bin\activate.cmd` | zatvorite prozor |

## Važno o MiniStack-u

- **Sve je u memoriji.** Posle `docker compose down` nema više tabele, Lambdi ni bucket-a. Posle
  `docker compose up -d` ponovo pokrenite `deploy` (i sve ostalo što je potrebno da aplikacija proradi).
- **API dobija novi ID** posle svakog restarta MiniStack-a (`http://<id>.execute-api.localhost:4566`). Novu
  adresu vidite sa `npm run url`.
- Na macOS-u Docker „spava" zajedno sa računarom, pa i zakazane Lambde tada ne rade.

## Rešavanje problema

| Problem | Rešenje |
|---|---|
| `Cannot connect to the Docker daemon` | Pokrenite Docker Desktop (Linux: `sudo systemctl start docker`) |
| `port is already allocated` (4566 ili 4577) | Nešto drugo koristi port (npr. MiniStack sa vežbi iz drugog foldera). Zaustavite ga |
| ``Inaccessible host: `ministack'`` | MiniStack ne radi: `docker compose up -d` |
| `Variables resolution errored ... env:OCM_API_KEY` | Nema `.env` fajla ili u njemu nema `OCM_API_KEY` |
| `HTTP Error 403: Forbidden` od OCM-a iz Lambde, a `curl` radi | OCM odbija Python-ov podrazumevani `User-Agent`. Pošaljite svoj, npr. `urllib.request.Request(url, headers={"User-Agent": "ev-chargers-matf/1.0"})` |
| `TypeError: Float types are not supported` | `boto3` traži `Decimal` umesto `float` za brojeve |
| `Task timed out after 6.00 seconds` | Podrazumevani timeout Lambde je 6 s. Povećajte ga (`timeout:` kod funkcije) |
| Pretraga za grad vraća 0, a punjači postoje | Ključ je tačan string: `"Beograd"` nije `"beograd"`, a ni `"Novi Sad "` (sa razmakom) nije `"Novi Sad"`. Normalizujte isto pri upisu i pri pretrazi |
| `Error: Failed to fetch`, a konzola kaže *blocked by CORS policy* | CORS nije podešen ili nije deployovan, ili adresa stranice nije baš ona iz `allowedOrigins` |
| `{"message":"Not Found"}` | Pogrešan API ID (MiniStack je restartovan) ili putanja. `npm run url` |
| `This site can't be reached` za `*.localhost` | Koristite Chrome ili Firefox |
| Browser preuzima `index.html` umesto da ga prikaže | Fajl je postavljen bez `ContentType: "text/html"` |
| Serverless ispisuje *deprecation* upozorenja | Očekivano za Serverless v3, bezopasno |

## Veliki pad broja punjača i oporavak

Ovo je dogovoreni postupak za buduću implementaciju iz faze3; sada još nema sync funkcije ni gotovih
administrativnih komandi. Ako izvor vrati više od20% manje od ciljnog broja prema Scan stanju tabele,
uvoz ne menja tabelu. Ponovljeni isti mali odgovor sam ne znači da je pad legitiman i ne spušta prag.

1. Sačuvaj logove i kompletan izvoz tabele kao lokalnu rezervnu kopiju bez ključa. Zabeleži stare i nove
   ID-jeve, broj preskočenih i duplikata, status izvora i vreme. Ne prepisuj .env.
2. Privremeno onemogući automatsku sinhronizaciju proverenim postupkom koji će biti dokumentovan u fazi3;
   ne zaustavljaj/resetuj MiniStack pre rezervne kopije jer stanje emulatora živi u memoriji.
3. Nezavisno proveri izvor i tačno koji ID-jevi nedostaju; pregledaj novo merenje i ranije uspešne logove.
   Ako pad nije objašnjen, sačuvaj postojeće podatke i zaustavi dalje pokušaje. Nemoj automatski povećavati
   dozvoljeni pad, isključivati zaštitu ili brisati celu tabelu.
4. Ako je veliki pad zaista potvrđen, Petar posebno odobrava pregledan spisak uklanjanja. Nad sačuvanom
   kopijom i trenutnim odgovorom proveri da ne uklanjaš postojeće poznate ID-jeve loših redova. Tek tada
   se ti konkretni odsutni ID-jevi ručno uklanjaju u lokalnom okruženju, pa se kontrolisano ponovi sync.
   Ovo nije automatski izuzetak od20% pravila. Tačne proverene komande i IAM za administraciju dolaze u fazi3.
5. Potvrdi sadržaj i broj tabele i tek onda vrati raspored. Zabeleži proveru i razlog ručne intervencije.

Bez posebnog broja poslednjeg uspeha, delimična greška može zahtevati isti postupak i kada nema pravog
pada izvora. Primer:100 starih ID-jeva,100 novih upisanih, brisanje zakaže→tabela200; retry sa100 izgleda
kao pad50%. Ovo ograničenje pokazano je Petru pre izmene plana; dokaz je
[proračun delimične greške](work/evidence/2026-12-26-22-scan-baseline-counterexample.txt).
Nema obećanja automatskog rollback-a ili da svaki ponovni poziv sam popravlja sve.

## Referentni gradovi

Predlog za Bolji grad koristi statičku listu51 RS referentne tačke iz
[GeoNames cities15000](https://download.geonames.org/export/dump/), preuzetu26.12.2026,
[CC BY4.0](https://creativecommons.org/licenses/by/4.0/). WGS84 koordinate su približni centri naselja,
ne granice gradova; tekst izvora ima prednost. Lista i hash izvora su u
[istraživačkom snimku](work/evidence/2026-12-26-23-city-reference.json), a
[svih70 predloga i58 tekstualnih poređenja](work/geography-measurement.md) su javno proverljivi u projektu.
Aplikativna lista/funkcija još nisu implementirane. GeoNames atribucija će stajati i na stranici.

## Poreklo i rad na projektu

Polazni materijal: [MATF, PROJEKAT](https://github.com/filhebriv/matf26-materijali/tree/main/PROJEKAT),
commit `507f17f85d5eb806966299da4a2c1cf2ed29a3dd`, preuzet 26.12.2026. Kursni primer
`07/07-shop` koristi se kao referenca za stil. U korenu preuzetog repozitorijuma nije pronađen LICENSE;
ovde se ne tvrdi da materijal ima neku određenu otvorenu licencu. Naknadno preuzet kod beleži se posebno.
Petar Popović radi samostalno; stvarna AI pomoć i njegove provere beleže se u [docs/AI_USAGE.md](docs/AI_USAGE.md).
