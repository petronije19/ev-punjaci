# Istraživanje — važeće stanje 26.12.2026.

**Provereno** = izvor otvoren ili navedena komanda izvršena; dokumentacija nije dokaz ponašanja emulatora. **Predlog/Pretpostavka** = projektni izbor koji nije dokazan izvršavanjem. **Neprovereno** = dokaz nedostaje. Plan, noreply i semantika priključaka potvrđeni su Petrovim porukama. Claude chat pregled bio je ograničen na poslate spec/plan/tasks i OCM merenje; nema pregleda celog repozitorijuma/koda. Petar je prihvatio nalaze i tražio važeće izmene u ovoj reviziji.

## Otvoreni izvori i tekuće odluke
Sve adrese u tabeli stvarno su otvorene 26.12.2026, osim zasebno navedenih neuspelih pokušaja.

| Izvor | Nalaz i važeća odluka |
|---|---|
| S1 [kurs PROJEKAT](https://github.com/filhebriv/matf26-materijali/tree/main/PROJEKAT), Git SHA507f17f85d5eb806966299da4a2c1cf2ed29a3dd; pročitan07/07-shop | Zadržan kursni stek i izvorni aplikativni fajlovi. Nije pronađen LICENSE u korenu; ne pripisujemo izmišljenu licencu. evidence/06 i21b. |
| S2 [OCM održavalac](https://community.openchargemap.org/t/api-keys-are-now-required/161), [uslovi](https://openchargemap.org/develop) | X-API-Key i keširanje; period60/5 prema Petru; jedan zahtev10000 po sync-u. Atribucija OCM/provajdera. |
| S3 [AWS GSI](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/GSI.html), [Query paginacija](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Query.Pagination.html) | Grad koristi Query, pratiti LastEvaluatedKey do kraja. Lokalna integracija još nije izvedena. |
| S4 [Serverless HTTP API](https://www.serverless.com/framework/docs/providers/aws/events/http-api), [plugin](https://www.serverless.com/plugins/serverless-localstack); instalirani v3 vodiči node_modules/serverless/docs/providers/aws/events/{http-api,schedule}.md | CORS samo poreklo naše stranice i GET; sintaksa pročitana i iz stvarno instaliranog3.40.0. |
| S5 [EventBridge rate pravila](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-create-rule-schedule.html) | Staro pravilo kao na vežbama; nova Scheduler usluga nije dodata. Dva automatska poziva tek dokazati u fazi3. |
| S6 [Python3.11 unicodedata](https://docs.python.org/3.11/library/unicodedata.html) | Transliteracija/NFKD, razmaci i eksplicitni aliasi; Petar potvrdio Indija=Indjija. Geofallback je zasebna čista funkcija. |
| S7 [OCM semantika](https://community.openchargemap.org/t/search-for-locations-with-x-amount-of-connectors/499), [zvanična šema](https://github.com/openchargemap/ocm-docs/blob/master/Model/schema/ocm-openapi-spec.yaml) | Quantity nisu isto što i NumberOfPoints; Petar konačno potvrdio potpun zbir iliN/A, broj mesta posebno. |
| S8 [AWS TTL](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/TTL.html) | Odloženo uklanjanje nije izbor za poređenje izvora; kontrolisani delete posle upisa. Stari predlog trajnog upsert-a nije važeći. |
| S9 [boto3 batch_writer](https://docs.aws.amazon.com/boto3/latest/reference/services/dynamodb/table/batch_writer.html) | Bafer i retry neprerađenih zahteva; eksplicitna deterministična deduplikacija pre poziva. Otvoren vodič1.45.8; glavni proces emulatora1.43.124; Lambda verziju tek izmeriti. |
| S10 [Python3.11 urllib.request](https://docs.python.org/3.11/library/urllib.request.html) | Zaglavlja, User-Agent i timeout bez nove HTTP biblioteke. |
| S11 [Compose profiles](https://docs.docker.com/compose/how-tos/profiles/), [Leaflet1.9.4](https://leafletjs.com/reference-1.9.4.html) | Test profil tek u fazi2; DOM/textContent u popup-u. |
| S12 [S3 website prava](https://docs.aws.amazon.com/AmazonS3/latest/userguide/WebsiteAccessPermissionsReqd.html), [PutObjectCommand](https://docs.aws.amazon.com/AWSJavaScriptSDK/v3/latest/client/s3/command/PutObjectCommand/) | Javno GetObject samo nad objektima; ContentType primer pročitan u07-shop. Web SDK stranica nije dala upotrebljiv tekst. |
| S13 [Grad Beograd](https://www.beograd.rs/lat/gradska-vlast/a88363/O-Gradskoj-vlasti.html) | Svih17 opština u spec.md; tekstualno mapiranje na Beograd, uz očuvan townRaw. |
| S16 [GeoNames dump](https://download.geonames.org/export/dump/), [Readme](https://download.geonames.org/export/dump/readme.txt), [About](https://www.geonames.org/about.html) | cities15000: naseljena mesta preko15000 ili glavni gradovi; WGS84 koordinate, CC BY4.0 i bez garancije tačnosti. Svi51 RS zapisi izdvojeni unapred, bez izbora prema OCM lokacijama. To su referentni centri, ne administrativne granice. |
| S17 [AWS Scan](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Scan.html) | Jedna stranica najviše1MB; sve stranice, ConsistentRead=true. Strong Scan nema snapshot izolaciju pri drugim piscima; plan zahteva jedan sync i bez drugih pisaca. |

## S14 — OCM profil, već izvršen
Dva serijska zahteva10000/20000: obaHTTP200,128 jedinstvenih ispravnih ID-jeva, isti tačan skup/SHA256,0 duplih ID-jeva i0 nevalidnih koordinata. evidence/2026-12-26-18-ocm-profile.txt/.json, sonda work/probes/ocm-profile.mjs. Ovo je ranije empirijsko istraživanje, **ne** budući protokol svakog sync-a i ne apsolutna garancija izvora. DurationMs u tom probe-u meri do zaglavlja, ne celo parsiranje.
Quantity potpun122, delimičan1, bez validnih5; NumberOfPoints128; obe veličine122, iste81, različite41. Nedostajući Town70, popunjeni Town sađ/ђ0. Konačna korisnička odluka: priključci su zbir potpunihQuantity, inačeN/A; NumberOfPoints broj mesta posebno.

## S15 — obe20% zaštite i uklanjanje zasebnog broja
Pad>20% je konzervativna projektna heuristika, ne pravilo AWS-a ili OCM-a, niti statistički izvedena garancija. Prethodni broj sada je stvarni paginirani Scan pre upisa, ne poslednji uspešni broj. Ciljni broj je |V∪P| prema spec/plan; procenat neispravnih redova B/R računa se odvojeno pre deduplikacije. Tačno20% prolazi, preko20% odbija ceo uvoz bez mutacije.
**Provereno proračunom pre promene:**100starih+100 potpuno novih upisanih, delete zakaže→200 u tabeli; retry100 iz izvora izgleda kao pad50% i blokira se. Stari sačuvani uspešni broj100 to ne bi blokirao. evidence/2026-12-26-22-scan-baseline-counterexample.txt. Primer prikazan Petru pre izmene; nije simulirana DynamoDB greška. Izričito prihvaćena jednostavnija arhitektura po njegovom zahtevu nema dodatni state; ograničenje i ručni oporavak su u README-u. Nema sync GetItem/PutItem dozvola.

## S18 — istraživanje Boljeg grada pre predloga praga
Preuzeta GeoNames cities15000 arhiva, SHA256 `1fc54d0179faf83f29f344ff4ec863e2285c899ea65e7ff4525a84faaeccd070`; lista51RS tačke i izvorna imena/ID/koordinate/populacija/datum u evidence/2026-12-26-23-city-reference.json. Posle17 beogradskih aliasa to je47 kanonskih naziva. Ne tvrdimo da je lista potpuna mapa svih srpskih gradova ili njihovih granica. Nema upita GeoNames-u pri radu aplikacije. Podaci će tek u fazi2 biti preneti u statički aplikativni fajl sa atribucijom.
Jedan novi OCM zahtev maxresults10000 vratio128 i isti ID-set SHA kao prethodno merenje (evidence/24). Sveden snimak sadrži samo ID/naziv/Town/koordinate, bez tajni. Istraživačka Haversine sonda koristi projektnu konstantu R6371.0088km i determinističan tie-break najmanjim geonameId, ne produkcionu funkciju. Komande u evidence/23/24/25; pune70+58 tabele u geography-measurement.md i JSON/CSV dokazima.

| Najveća udaljenost km | Od70 dobija grad | Ostaje nepoznato |
|---:|---:|---:|
|10|48|22|
|15|53|17|
|20|57|13|
|25|59|11|
|30|68|2|
|40|69|1|
|50|70|0|

**Predlog posle merenja:**20km uključivo, bez zaokruživanja pre poređenja. To pokriva81,43% nedostajućih, a izostavlja udaljene asocijacije poput Kopaonik→NoviPazar29km i Termovent→Negotin44,52km; ne služi maksimalnom popunjavanju praznina po svaku cenu. Prag još čeka Petrov izbor; nije implementiran.
Sa tekstom58 lokacija:30 se slaže sa najbližim kanonskim gradom (51,72%),28 razlikuje;23 tekstualna mesta nisu na listi. Od35 tekstova koji jesu na listi30 se slaže (85,71%). Obe stope zavise od definicije „najbliži centar“ i nisu tačnost administrativne pripadnosti. Tekst ima prednost u svih58. Ne menjati ga samo zbog neslaganja ili zato što je malo mesto van liste.

## Nedostupno i još neprovereno
Web PROJEKAT nije otvoren, pročitan stvarni Git klon. OCM/develop/api dao je samo navigaciju; Swagger, pretpostavljeniAPI/README, sirovi Serverlessv3 vodič i verzijski boto1.43.124URL nisu bili dostupni. Za Serverless pročitan lokalni vodič. Ovi neuspešni izvori nisu dokaz.
Verzije: Serverless3.40.0/plugin1.4.0,Leaflet1.9.4,MiniStack1.5.41,StackDeck26.0.4,S3SDK3.1185.0 zaključan lock-om; node22-alpine tag nije immutable pin. Test runner, aplikacija, stvarnaLambda,IAM/CORS/rate/paginacija/S3/browser tek se proveravaju. GeoNames i OCM merenja su istraživanje faze1, ne početak faze2 ili prolaz aplikativnog testa.


## Faza2 — zvanična sedišta, potvrđene odluke i dokazi
Prethodna cities15000/20km studija gore je istorija; važeća lista i prag su promenjeni na Petrov zahtev pre testova. Otvoreni26.12.2026: [RZS dataset](https://data.gov.rs/sr/datasets/opshtine-i-gradovi/), [SIFOPS JSON](https://opendata.stat.gov.rs/data/WcfJsonRestService.Service1.svc/dataset/SIFOPS/1/json), [RPJ](https://stat.gov.rs/sr-latn/oblasti/registar-prostornih-jedinica-i-gis/), [statutNiša](https://www.ni.rs/wp-content/uploads/2025/08/%D0%A1%D1%82%D0%B0%D1%82%D1%83%D1%82-%D0%93%D1%80%D0%B0%D0%B4%D0%B0-%D0%9D%D0%B8%D1%88%D0%B0-5.pdf), [zvanična16naseljaNS](https://skupstina.novisad.rs/wp-content/uploads/2022/08/doc-34-27-sednica-2022.pdf?lang=lat). GeoNames RS.zip stvarno preuzet i iz njega izdvojene šifre/sedišta i izabrani obični PPL kada sedište nije administrativno označeno. Babušnica/Brus/Inđija ne smeju nestati zbog featurecode-a; parentcentri Niša označeni su kao takvi. EngleskiBelgrade dodat kao eksplicitna capitalname veza posle draft32, bez prećutnog proglašavanja potpune liste. Zvaničnih204 reda uključuju6 gradskih agregata;175 veza objašnjeno,29 van RS izvoza navedeno;167 tačaka/145 kanonskih imena. Puna tabela/audit32c i municipal-reference-review.md.
Sva prethodna51 imena pregledana: Futog→NoviSad,Sremčica→Beograd,NovaPazova→StaraPazova; gradske opštine Niša/Požarevca/Vranja/Užica imaju roditelja. Stvarni posebni Town nazivi dodatno provereni po šiframa u settlementReview. Palilula je posebno prostorno razrešenje, ne jednostrani alias. U prvom probe-u33 nije razrešena; ispravljeno u33b pre testova, originalni izlaz ostao.
Prag15km, uključivo, ostaje smislen:68/70 dodela,2unknownKopaonik15,81km,56/58 saglasnih tekstova. TekstŠašinci čuva kanonskuSremskuMitrovicu i OMVBeška čuvaNoviSad iako je bliži drugi centar. Promene/unknown/neslaganja su u municipal-remeasurement.md. Nije ground-truth ili državna pokrivenost, tekst ima prednost.
[Test dokumentacija8.3](https://docs.pytest.org/en/8.3.x/) i [Decimal3.11](https://docs.python.org/3.11/library/decimal.html) otvoreni; test alat izabran po planu. Python3.11.18 digest iz build35,pytest8.3.5 i tri test zavisnosti pinovani; zaključani build39 isti image hash. Testovi su napisani pre implementacije; minimalni NotImplemented interfejsi dodati da RED nije importgreška. RED36:123fail/8pass, GREEN37:131pass,sha38neizmenjen. Snapshot40 proverio stvarni converter bez mreže/DynamoDB-a nad128 ranije sačuvanih lokacija:57text/69coordinates/2unknown. Ovo ne dokazuje handler/sync/IAM/API/browser.
[gh repo create vodič](https://cli.github.com/manual/gh_repo_create) otvoren pre kreiranja; Petar lično instalirao/prijavio gh. Potvrđen nalogpetronije19, kreiranprivatanrepo,pushsamomain/50f9bfa;41 potvrđujeprivate/defaultmain. Globalni gitidentitet nije menjan.


## Dokumentovano ograničenje — Brestovac
Najbliže referentno sedište nije nužno prava opština. Za Ledi MS Brestovac264470, izvor nema Town; postojeći algoritam daje Doljevac7,11km, Leskovac je17,46km. Zvanični UAP spisak i Putevi Srbije potvrđuju naselje Brestovac pod Leskovcem; tačna pripadnost samog tačke punjača nije dokazana bez granica. Izvori i razdvojeni statusi u geography-limitations.md/evidence53. Prag ostaje15km; nema promene algoritma/liste ili izuzetka po punjaču. Koordinatni grad u UI-ju ostaje označena procena, ne administrativna potvrda.


## Dopuna 2026-12-27 — pregled detalja i radni tok
Provereno merenjem04b:128 istihID-jeva u compact=true/false, bez promena gradova/koordinata/Quantity/brojamesta. Compact=false daje sve nazive konektora128/128 i naziv izvora128/128; snaga barjednog123/128, svih122/128. Izabrano compact=false umesto zasebnog referentnog zahteva/cache-a: jedan HTTP poziv po osvežavanju, bez nove zavisnosti. Reference/ConnectionType i DataProvider se vraćaju uz lokacije; merenje je dokaz za ovaj snimak, ne obećanje buduće potpunosti.
Petar je prijavio Claude čitalački pregled towns.py i charger_data.py i dobru strukturu; to nije izvršavanje testova ili nezavisan pregled budućih handlera.
Palilula API:400 sa objašnjenjem da naziv postoji u Beogradu i Nišu i zahtevom da se upiše grad; faza5 prikazuje tu poruku. dataProviderUrl se u fazi5 pretvara u link samo za http:// ili https://; ostali stringovi nisu linkovi.
Ograničenje: tekst ima prednost. Punjač sa tekstom Zlatibor traži se pod Zlatiborom, dok obližnji bez teksta može biti pod Čajetinom. Nema izuzetaka po punjaču,15km ostaje.
Novo pravilo Petar: učenje29.12 bez blokiranja rada; lokalni dnevnici ignorisani. Faza2 provere55/56 exit0, odobren PR1 i merge. Faze3/4 zasebne grane, testovi pre koda, autonomni commit/push posle testova/tajni; merge čeka Petra.

## Otvorena zvanična dokumentacija za faze3/4 (27.12)
- https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Query.Pagination.html — pratiti LastEvaluatedKey do kraja, čak i prazne stranice.
- https://docs.aws.amazon.com/boto3/latest/reference/services/dynamodb/table/batch_writer.html — batch_writer obrađuje neobrađene stavke i dedup ključeva.
- https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-cors.html — gateway obrađuje preflight i dozvoljene origins/methods; CORS ograničava browser, nije autentikacija.
- https://raw.githubusercontent.com/serverless/serverless/v3.40.0/docs/providers/aws/events/schedule.md — v3 rate i enabled, podrazumevani EventBridgeRule.
- https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-function.html — ReservedConcurrentExecutions svojstvo; MiniStack CF nije primenio (07), direktni lokalni API jeste (15).
- https://openchargemap.org/develop/api otvoren, ali vratio samo navigaciju; nije dokaz parametarske semantike. Merenje04b je neposredan dokaz razlikecompact. V3functions/http-api raw stranice i inicijalniServerlessschedule URL nisu bili dostupni, ne navoditi ih kao pročitane.

Provereno21: compact POI118412B +referencedata532270B daje iste nazive kao expanded POI467354B. Za sve128 lokacija nazivi konektora/provajdera se poklapaju. Expanded je jednostavniji i u ovom istraživačkom poređenju manji od zbira dva odgovora; referentni cache mogao bi štedeti kasnije, ali traži drugu logiku i nije potreban.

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

Otvoreni izvori27.12 za ovu izmenu:
- Python3.11logging propagate/hasHandlers: https://docs.python.org/3.11/library/logging.html — ancestor handler sprečava dupli ispis.
- EventBridge rate: https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-scheduled-rule-pattern.html —1minute, veće minutes, pozitivnavrednost.
- Leaflet1.9.4: https://leafletjs.com/reference-1.9.4.html — featureGroup, fitBounds, Popup HTMLElement i keyboardmarker.
- S3websiteconfig: https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-properties-s3-bucket-websiteconfiguration.html
- S3 public policy: https://docs.aws.amazon.com/AmazonS3/latest/userguide/WebsiteAccessPermissionsReqd.html —publicGetObject samoobjekti, newrite/list.
Kursni raw upload-web.js URL nije bio dostupan; ne tvrdimo da je pročitan. Postojeći starter je stilskareferenca, noviupload je napisan sa već prisutnimSDK-jem.

## Playwright, 27.12 — stvarno otvorena zvanična dokumentacija
https://playwright.dev/docs/locators — role/label preporučeni, locator se ponovo razrešava.
https://playwright.dev/docs/test-assertions — webassertions čekaju uslov, to nije ponavljanje celog testa.
https://playwright.dev/docs/test-projects — DesktopChrome i Pixel7 projekti sa izolovanim context-om.
https://playwright.dev/docs/test-webserver — posebni mali server samo za negativnoCORS poreklo; prava aplikacija ostajeS3.
https://playwright.dev/docs/trace-viewer — retain-on-failure radi i uzretries0.
https://playwright.dev/docs/docker — image1.66.0-noble sadrži browser, npm package posebno; verzije moraju odgovarati.
Odabrano1.66.0 dostupno u npm, image povučen i digest34fd38488e4367bb217f88795119f8f07eb2822ee8684d7f24d3430945319bbe potvrđen.
Mrežne opcije: host network zavisi odDockerDesktoppodešavanja; host-gateway/resolver zahteva dodatna imena;
network_mode service:ministack deli loopback bez menjanja URL-a. Poslednja opcija stvarno proverena93,
browser je dobio isti S3origin/status200. Nije potrebna host instalacija.

## Faza6: Scan, klasteri, GetItem — zvanični izvori otvoreni 2026-12-27
https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Scan.html
Scan čita celu tabelu; jedna stranica najviše1MB; nastavlja se LastEvaluatedKey, ne dužinom Items.
Opcije: Query GSI ne uključuje nepoznate gradove; dodatni all-index nepotrebna infrastruktura; Scan je jednostavan za mali nacionalni keš i samo eksplicitno dugme. Nije obrazac za velike tabele; sync i reader imaju svaki samo potrebne dozvole.
https://github.com/Leaflet/Leaflet.markercluster
Odobren Leaflet plugin, MIT, spiderfy za preklopljene markere; pin1.5.3 proveriti iz paketa pre implementacije.
https://docs.aws.amazon.com/amazondynamodb/latest/APIReference/API_GetItem.html
GetItem koristi primarni ključ; odsustvo Item znači404, ne400. Posebna funkcija i uloga samo GetItem.

Markercluster1.5.3: web alat nije otvorio raw/unpkg URL, zatim zvanični npm paket preuzet urllib-om. README/package.json/MIT-LICENCE pročitani iz ignorisanog vendor foldera;1.5.3 potvrđen, SRI128 iz stvarnih bajtova. Prilagođen iconCreateFunction znači da Default.css nije potreban (README). Bez animacije i bez removeOutsideVisibleBounds: mali keš, jednostavniji i stabilan pristupačan prikaz celog rezultata.
