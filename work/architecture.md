# Arhitektura — posle prihvaćenog Claude chat pregleda

**Provereno:** plan je odobren uz Petrove izmene. **Provereno unit testovima:** čista normalizacija/geofunkcija/konverzija faze2 (131 test). **Neprovereno:** infrastruktura, sync/API/UI. Starter još ima TODO resurse (`serverless.yml:52`,`:57`), nedovršene handlere (`functions/sync_chargers.py:18`,`:28`,`:35`, `functions/get_chargers.py:13`) i TODO pretragu (`web/app.js:22`). Početni deploy nije dokaz aplikacije (evidence/05).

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
Scan ni uz strong read nije snapshot pri konkurentnim piscima; plan zahteva jedan sync i bez drugih pisaca. ReservedConcurrency podršku tek proveriti. Parcijalni upis/brisanje nije atomski rollback; broj u tabeli posle greške nije nužno poslednji uspešni skup. Primer100 starih+100 novih→200, pa retry100 blokiran, pokazan je Petru pre izmene (evidence/22). README opisuje backup, proveru i odobren ručni oporavak; nema tihog spuštanja praga.
**Provereno:** glavni proces emulatora Python3.13.18/boto1.43.124, health MiniStack1.5.41 (evidence/08). **Neprovereno:** stvarna Lambda, raspored, IAM, CORS, GSI, paginacija i mapa. Probe paketa ponoviti u projektu. Zajedničko Compose ime hello-lambda (`docker-compose.yml:8`) znači da se pri oporavku ne resetuje slepo celo okruženje.


## Stvarno završeno u fazi 2
functions/towns.py sada sadrži normalizaciju,nearest_town,resolve_town i poreklo; functions/charger_data.py čist to_item; JSON referenca ima167 tačaka/145 kanonskih sedišta, izvor/obuhvat po RZS i GeoNames. Stara sync_chargers.to_item placeholder funkcija još nije povezana sa čistim converter-om; to je faza3 uz handler testove. Niš/Palilula i pridružena naselja razrešena su prema odobrenom planu.
Test profil ima samo readonly functions/tests/pytest.ini mountove, bez .env; Docker build context samo requirements i Dockerfile. RED36→GREEN37,hash38 i128record smoke40 dokazuju ovaj čisti sloj, ne cloud servise. Main50f9bfa je pushovan na privatanrepo, faza2 čeka kapijuB nafeature/town-normalization.


## Dokumentovano ograničenje — Brestovac
Najbliže referentno sedište nije nužno prava opština. Za Ledi MS Brestovac264470, izvor nema Town; postojeći algoritam daje Doljevac7,11km, Leskovac je17,46km. Zvanični UAP spisak i Putevi Srbije potvrđuju naselje Brestovac pod Leskovcem; tačna pripadnost samog tačke punjača nije dokazana bez granica. Izvori i razdvojeni statusi u geography-limitations.md/evidence53. Prag ostaje15km; nema promene algoritma/liste ili izuzetka po punjaču. Koordinatni grad u UI-ju ostaje označena procena, ne administrativna potvrda.
