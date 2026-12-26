# Važeći plan — Petrove izmene posle delimičnog Claude pregleda

**Provereno:** Petar je odobrio plan/noreply i konačnu semantiku priključaka. Prihvatio je nalaze Claude chata nad spec/plan/tasks i OCM merenjem, ne nad celim repozitorijumom. Nema commita ni faze2. Broj20km za geografiju je predlog posle merenja, čeka njegovu ocenu.
Rešenje u dve rečenice: Jedan periodični OCM zahtev napaja DynamoDB, uz obradu loših/duplih redova, zaštite i redosled provera→upis→brisanje. Grad dolazi prvenstveno iz teksta, inače iz najbližeg referentnog centra, a stranica preko API-ja prikazuje mapu, nacionalnu listu i detalje.

| Odluka | Opcije i važeći izbor | Razlog / izvor |
|---|---|---|
| Stek | MiniStack, DynamoDB+TownIndex, sync/get Lambde, HTTP API i S3 | Odobren početni stek; PDF i research S1–S5 |
| OCM | Jedan zahtev RS/maxresults10000 po osvežavanju; ranije10000/20000 je istraživački dokaz, ne runtime protokol | Petar/Claude dopuna3; manji teret izvora |
| Raspored | Jedan SYNC_INTERVAL_MINUTES, default60/odbrana5, početni invoke | Dva uzastopna automatska poziva dokazati u fazi3 |
| Grad | Normalizacija + svih17 opština→Beograd + eksplicitni indija→indjija; tekst ima prednost, zatim koordinatni fallback | Petrova dopuna2; zvaničan grad, GeoNames |
| Lista i udaljenost | 51 RS referentna tačka iz zamrznutog GeoNames cities15000; opcije10/15/20/25/30/40/50km; predlog20km uključivo | Merenje svih70 pre predloga;57/70 pokriveno,13 nepoznato; geometrijski centri nisu administrativne granice |
| Priključci | Potpun Quantity zbir iliN/A; NumberOfPoints kao broj mesta posebno | Petar konačno potvrdio, evidence/18 |
| Loši redovi | Preskoči/loguj, čuvaj postojeći poznatID; >20% loših sirovih redova odbija ceo uvoz | Petrova dopuna4; optional podaci/N/A nisu obavezna schema greška |
| Dupli ID | Validan red pre nevalidnog; najnoviji validan UTC DateLastStatusUpdate; nepoznat datum najstariji; tie lex-min kanonskogJSON | Uvek isti izbor nezavisan od redosleda, bez nove biblioteke; log broja/ID/pravila |
| Referentni broj | Scan pre upisa, bez __sync_state__ | Manje stanja i IAM-a; slabiji oporavak prikazan pre promene u evidence/22 |
| Proširenja | Bolji grad u fazama2/3, pa Cela Srbija, pa Detalji | Izričit nov redosled; više nije vremenski uslovno |

## Sinhronizacija i zaštite
1. Jedan HTTP zahtev, X-API-Key iz okruženja i sopstveni User-Agent, timeout. HTTP/JSON/top-level greška, prazna lista ili raw count>=10000: log i izlaz bez promene tabele.
2. Validiraj redove (obavezni ispravanID i koordinate), prebroj B od R; loguj svaki preskočeni red bez ključa i bez celog raw odgovora. Ako B*5>R, odbij ceo uvoz pre mutacije. Deduplikacija po pravilu iz tabele, loguj i identične i konfliktne duplikate. Kanonski JSON ima sort_keys i stabilne separatore; poredi se leksikografski najmanji pri istom vremenu. Opcioni nepoznati podaci ostaju N/A, ne odbacuju zapis.
3. Paginated Scan osnovne tabele sa ConsistentRead=true daje stare ID-jeve O i broj |O|; ne oslanjati se na Count jedne stranice. Jedan sync u toku (reservedConcurrency1; potvrditi na emulatoru), bez drugih pisaca tabele. AWS ni za strong Scan ne garantuje jedinstven snapshot pri konkurentnim izmenama; ta operativna pretpostavka je izričita.
4. S=svi poznati ID-jevi iz odgovora (i nevalidnih redova); V=izabrani validni redovi; P=(S−V)∩O. Ciljni broj N=|V∪P|, da preskočeni novi zapisi ne naduvaju pokrivenost. Ako je |O|>0 i N*5<|O|*4, odbij sve promene. To je prag pada>20% prema stvarnom Scan stanju, ne prema poslednjem uspešnom uvozu. Nijedan validan red→odbij. Prvi uvoz: O je prazno pa nema osnove za relativni pad; ostale zaštite važe.
5. Upiši V batch_writer-om; tek po uspehu svih upisa briši O−S. Poznati neispravni stariID je u S i ostaje netaknut. ID se pre toga bez nagađanja kanonizuje iz pozitivnog integer-a (ne bool) ili stringa ASCII cifara, prema spec.md. Ako upis zakaže, nema brisanja; ako brisanje zakaže, prijavi neuspeh i broj završenih operacija. Nema rollback-a niti atomskog prebacivanja skupa. Nema meta-zapisa ili završnog PutItem-a.

Prag20% je konzervativna heuristika, ne izmerena statistička garancija: gubitak više od petine traži proveru, a manji legitimni odlasci mogu da se uklone. Isto20% za loše redove je jasno odvojena mera kvaliteta. Testirati oba na granici i preko nje. Jedno preuzimanje ispod limita samo po sebi nije dokaz potpune liste; prihvatamo empirijski početni dokaz i navedene zaštite prema Petrovom izboru.

## Uklanjanje posebnog broja: pokazano ograničenje pre izmene
**Provereno sintetičkim proračunom**, nije izazvan kvar baze: O=100 starih, izvor100 potpuno novihID-jeva, svi upisi uspeju, brisanje zakaže odmah. Tabela ima200; retry sa ispravnih100 sada deluje kao pad50% i biće odbijen, dok bi broj poslednjeg uspeha100 dozvolio retry. Dokaz evidence/2026-12-26-22-scan-baseline-counterexample.txt, korisniku pokazan pre promene plana. Nema obećanja da svaki retry automatski popravlja stanje. Svesno biramo Petrov zahtev bez dodatnog stanja; oporavak je ručno pregledan postupak u README-u. Bez automatskog spuštanja praga ili tihog brisanja radi prolaza.

## Bolji grad: izbor posle merenja
Čista funkcija bez mreže/DynamoDB računa Haversine pravolinijsko rastojanje, R=6371.0088km, bira tačku sa najmanjim rastojanjem (isti rezultat pri tie preko najmanjeg geonameId). Lista je svih51 RS zapisa iz GeoNames cities15000,47 kanonskih naziva posle beogradskih aliasa; nije birana prema punjačima. Izvor/licenca/SHA u evidence/23; prenos u functions podatke tek u fazi2 posle RED testova.
Tekst je upotrebljiv prema spec.md i ima prednost i van liste. Nedostajući tekst→najbliži centar do predloženih20km; dalje→nepoznato bez GSI town. townRaw ostaje original, townSource=text/coordinates/unknown; za coordinates sačuvati townDistanceKm i jasno označiti popup. Nema Beograda iz prefiksa11. Referentni naziv Belgrade prikazuje se kao Beograd.
Provereno: isti128ID skup novim jednim zahtevom;70 bez teksta,58 sa tekstom. Kandidati10/15/20/25/30/40/50km pokrivaju48/53/57/59/68/69/70 od70. Predlog20km izbegava veće udaljene asocijacije kao Kopaonik→Novi Pazar29km. Slaganje30/58 (51,72%);23 tekstualna naziva nisu u maloj listi, a od35 koji jesu30 se slaže (85,71%). To nije validirana tačnost; svih58 tekstova ostaje merodavno. Puni redovi i kandidati u geography-measurement.md; udaljenost se ne zaokružuje pre poređenja praga.

## IAM, fajlovi i redosled
Sync samo dynamodb:Scan i dynamodb:BatchWriteItem nad ARN tabele; uklonjene potrebe GetItem/PutItem za state. GetChargers Query nad tačnim TownIndex ARN; nacionalni prikaz dodaje Scan nad tabelom, detalji GetItem nad tabelom svojoj funkciji. Nema wildcard akcija.
Faza2: test runner i RED, normalizacija, čista geofunkcija/statička lista i converter (townSource, mesta/priključci, detalji); faza3: sync, zaštite, logovi, upis/brisanje, geofallback, schedule/IAM. Faza4: API; faza5: UI/S3 i sva tri prikaza porekla grada. Faza6: Cela Srbija pa Detalji. Faza7: start/README/novi klon/proba. GeoNames atribucija u README-u i stranici. Bez novih runtime biblioteka, gradskih API-ja ili geobaze. Prvo sve obavezno do28.12; proba29.12; kapijaC30.12.pre10h. Bolji grad je sada obavezni deo odobrenog obima, ne rezerva koja se prećutno odlaže.
