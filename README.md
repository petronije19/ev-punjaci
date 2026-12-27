# EV punjači u Srbiji

Petar Popović, samostalan projekat iz predmeta Razvoj aplikacija u oblaku.
Zahtevi: [projekat.pdf](projekat.pdf), rok30.12.2026 u12h.

**Provereno27.12:** normalizacija/konverzija, tabela i sync na MiniStack-u.
API je proveren u fazi4; mapa/S3 i jedna start komanda tek u fazama5/7.
Nema deploy-a na pravi AWS. Stanje i dokazi: [work/HANDOFF.md](work/HANDOFF.md).

## Pokretanje trenutne verzije

Potrebni su Git i Docker sa Compose. Node/Python na računaru nisu potrebni.

```sh
docker compose up -d
./bin/npm ci
# Samo pri prvom pokretanju i ako .env ne postoji:
test -f .env || cp .env.example .env
# Vlasnik računara sam upisuje OCM_API_KEY u .env. Ne šaljite ključ u chat.
./bin/npm run deploy
./bin/npm run invoke -- syncChargers
```

Ključ se pravi na Open Charge Map: Sign in → My profile → My apps → Register an Application.
Samo syncChargers dobija ključ i šalje ga kroz X-API-Key, nikad u URL-u.
.env, .serverless i node_modules su ignorisani; .serverless sadrži upakovan ključ i ne kopira se u dokaze/predaju.
MiniStack1.5.41 je na localhost:4566; StackDeck konzola na http://localhost:4577.
Stanje je samo u memoriji: ne radite docker compose down radi običnog ponovnog deploy-a.

## Osvežavanje i testovi

EventBridge je tajmer koji poziva syncChargers, Lambda funkciju za preuzimanje.
Jedan OCM zahtev RS/maxresults10000/compact=false vraća podatke koje čuvamo u DynamoDB.
Prvi ručni invoke popunjava tabelu pre prvog automatskog poziva.
Raspored je60 minuta; za odbranu se menja samo jedno podešavanje:

```sh
SYNC_INTERVAL_MINUTES=5 ./bin/npm run deploy
# Povratak na podrazumevanih60:
./bin/npm run deploy
docker compose --profile test build test
docker compose --profile test run --rm test
bash scripts/check-no-secrets.sh
./bin/npm run logs -- syncChargers
```

Wrapper bin/npm posle deploy-a postavlja/proverava reserved concurrency1 direktnim lokalnim API-jem:
MiniStack CloudFormation nije primenio deklarisano svojstvo. Nije menjana biblioteka ili verzija.
Konkurentnost1 je podešavanje za jednog pisca; ne predstavlja dokaz kompletnog AWS IAM/scheduler ponašanja.
Unit testovi rade u pinovanom Python3.11.18/pytest8.3.5 kontejneru bez .env, mreže ili baze.
Test buildcontext uključuje samo Dockerfile i testrequirements; nema dodavanja biblioteka aplikaciji.

## Potpunost i zaštite uvoza

Ranije istraživanje uporedilo je dva velika limita i dobilo iste128 jedinstvene lokacije.
Runtime pravi jedan zahtev, ne ponavlja poređenje limita. Greška/prazno/dostignutlimit10000,
višeod20% neispravnih redova ili pad očekivanog broja veći od20% odbija ceo uvoz pre upisa.
Tačno20% prolazi. Scan čita sve stranice prethodne tabele; nema posebnog sync-state zapisa.
Pojedinačni loš red se loguje i preskače; poznatID štiti stari zapis od brisanja.
Duplikati: validan red, zatim najnoviji validanUTC datum, zatim najmanji kanonskiJSON.
Svi upisi moraju uspeti pre brisanja ID-jeva odsutnih iz celog odgovora izvora.
Delimičan neuspeh nije atomski rollback; čuvaju se logovi i greška ostaje vidljiva.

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


## Ograničenja prikaza i detalja

Najbliže sedište nije potvrda opštine: Ledi MS Brestovac dobija najbliži Doljevac,
a naselje Brestovac je u Leskovcu. [Dokaz i granice zaključka](work/geography-limitations.md).
Tekst ima prednost: Zlatibor iz teksta traži se pod Zlatiborom, obližnji bez grada može biti pod Čajetinom.
Nema izuzetaka po punjaču, prag15km ostaje.
Nepotpun Quantity daje N/A, broj mesta je NumberOfPoints zasebno; False znači Ne, ne nedostajući podatak.
Merenje04b/21:128 naziva konektora i izvora sa compact=false;123 lokacije imaju barjednu snagu,122 sve.
Compact=false odgovara compact+reference join-u, uz jedan umesto dva zahteva i bez referentnog cache-a.
Stranica u fazi5 traži grad kada je uneta sama Palilula i pravi provider link samo za http:// ili https://.

## Poreklo i rad na projektu

Polazni materijal: [MATF, PROJEKAT](https://github.com/filhebriv/matf26-materijali/tree/main/PROJEKAT),
commit `507f17f85d5eb806966299da4a2c1cf2ed29a3dd`, preuzet 26.12.2026. Kursni primer
`07/07-shop` koristi se kao referenca za stil. U korenu preuzetog repozitorijuma nije pronađen LICENSE;
ovde se ne tvrdi da materijal ima neku određenu otvorenu licencu. Naknadno preuzet kod beleži se posebno.
Petar Popović radi samostalno; stvarna AI pomoć i njegove provere beleže se u lokalnom, nepraćenom docs/AI_USAGE.md.


## Ograničenje koordinatnog grada
Najbliže sedište nije nužno prava opština. Ledi MS Brestovac dobija Doljevac7,11km, iako zvanični izvori naselje Brestovac svrstavaju u Leskovac, čiji je centar17,46km daleko. To je dokumentovan primer ograničenja, ne ispravljen izuzetak. Tačna pripadnost punjača bez granica nije potvrđena;15km i isti algoritam ostaju. [Izvori i dokaz](work/geography-limitations.md). Koordinatno određeni grad mora biti jasno označen kao procena.

## Provera završenih faza3 i4

```sh
bash scripts/check-stages-three-four.sh
```

Očekivano178testova i tajneOK;128sačuvanih punjača,29istihID za Beograd/Београд/Zemun.
Pretraga samePalilule daje400 i traži Beograd ili Niš; nepoznatgrad200 sa praznimskupom.
API Get/chargers čita samoTownIndex, ne zoveOCM. CORS dopuštaGET samo sa budućeS3stranice
http://ev-chargers-web-local.s3-website.localhost:4566; CORS nije autentikacija.
URLAPI se menja poslerestarta; kontrolnascripta ga otkriva i koristiHost zaglavlje da zaobiđe terminalskiDNS.
Pravi5min logovi19 su istorijski dokaz; sadašnjipravilo60min. Browser/mapa/S3 još nisu urađeni.
