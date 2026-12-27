# Plan — važeće odluke i granica faze 2

Rešenje: periodični sync jednim OCM zahtevom čuva podatke i bezbedno briše odsutne ID-jeve posle provera/upisa. Čista normalizacija/koordinatno razrešenje daje kanonski grad, a S3 stranica preko HTTP API-ja prikazuje mapu, nacionalni skup i detalje.

## Potvrđeno i izabrano
- Prvi commit50f9bfa je napravljen posle stvarnog student baseline30, ponovljenih tajni i dva tačna odgovora uz deklarisanu Claude pomoć. Faza2 radi na feature/town-normalization; faza2 je spojena krozPR1 nakon provera55/56.
- Lista167 tačaka/145 kanonskih naziva: GeoNames RS, potvrda šifara/naziva RZS SIFOPS. Audit175 povezanih/29 van izvoza od204 teritorijalna reda, uključujući6 zbirnih gradova; pregled svih51 starih centara. Izvori/licence/hash/data u town_reference.json i research.md, bez pretpostavke potpune državne pokrivenosti.
- Referentni mali gradovi Paraćin/Šid/VrnjačkaBanja i druga sedišta ne zavise od praga populacije. Sremčica/Futog/NovaPazova i gradske opštine su kanonizovani prema roditelju, ne predstavljeni kao zasebni gradovi. Dodatni konkretni Town nazivi provereni po GeoNames/RZS šiframa; izvorni tekst ostaje u townRaw.
- Niš aliasi i Palilula: kvalifikovan naziv je tekst; bare naziv zahteva koordinate i izbor samo između Beograda/Niša do15km. Bez razrešenja unknown; budući API traži naziv grada.
- Haversine,R6371.0088km,najmanji geonameId razrešava isti razmak,graničnih15km uključivo bez zaokruživanja pre poređenja. Tekst ima prednost. Merenje68/70,56/58 i131 unit test potvrđuju upotrebljivost izabranog praga, ne geografske granice. Samo razlike/unknown/neslaganja u municipal-remeasurement.md.
- Runtime nema nove biblioteke: standardni Python, statički JSON i Decimal. Testovi su u Python3.11.18 kontejneru sa pinovanim image digest-om i pytest8.3.5/iniconfig2.0.0/packaging24.2/pluggy1.5.0. Buildcontext samo Dockerfile i testrequirements, bez.env. RED/GREEN i isti testhash sačuvani.
- Priključci su potpun Quantity zbir iliN/A, NumberOfPoints broj mesta posebno. Converter čuva detalje/poreklo i odbija loše obavezne podatke ValueError-om; samo handler u fazi3 odlučuje preskakanje/logovanje.

## Sync — realizovana odobrena bezbednost
Jedan GET RS/maxresults10000,X-API-Key,User-Agent,timeout15s; rate60/5 preko SYNC_INTERVAL_MINUTES,početniinvoke. HTTP/JSON/top-levelgreška,prazno ili rawcount>=10000 loguju se i ne menjaju tabelu.
R=broj sirovih redova,B=nevalidni redovi pre deduplikacije. Odbiti akoB*5>R; inače loguj/preskoči pojedinačno. S=svi poznati ID-jevi odgovora,V=deterministični validni izabrani redovi. Duplikati validan→najnoviji validanUTC DateLastStatusUpdate→lex-min kanonskiJSON,nezavisno od redosleda. PoznatID se kanonizuje pozitivnim int-om ili ASCII ciframa,ne bool.
Kompletan paginirani Scan,ConsistentRead=true,daje O preupisa. P=(S−V)∩O čuva poznate stare loše redove,N=|V∪P|. BezV ili (|O|>0 iN*5<|O|*4) odbija sve. Zatim sviupisiV,brišiO−S tek kada sviupisi uspeju. Nema __sync_state__,GetItem/PutItem za sync ili automatskog rollback-a. Scan nije snapshot uz drugepisce; jedan sync i bezdrugihpisaca,proveriti rezervisanu konkurentnost naemulatoru.
Poznatoograničenje:100starih+100novih,deletezakaže→200, retry100 blokiran kaopad50%. Primer22 pokazan preizmene i Petar ga prihvatio; ručni oporavak README uz backup/potvrdu/spisakodobrenihuklanjanja, bez tihog povećanja praga. Obe20%zaštite heuristike,negarancijeizvora. Ponovljeni malirezultat sam ne odobrava destruktivnu promenu.
Sync IAMsamoScan/BatchWriteItem nadtabelom; getQuerynatačnomTownIndexARN; CelaSrbijaScan i DetaljiGetItem svojojfunkciji. CORSsamonašeporeklo/GET; S3javnoGetObjectsamoobjekata. Sve ovo tek dokazati u fazama3–5.

## Fajlovi, redosled i provera
Faza2 sada: functions/towns.py,charger_data.py,town_reference.json;tests/test_towns.py,test_charger_data.py,Dockerfile,requirements-test,Compose testprofil,pytest.ini,.dockerignore. Normalizacija,grad i konverzija su čistefunkcije beztabele/mreže. RED36=123fail/8pass,GREEN37=131pass,hash38OK,realnisvedenisnimak40=128,57text/69coordinates/2unknown.
Faza3 sync+schema/duplikati/zaštite/brisanje/geografijauDynamoDB-u/raspored/IAM. Faza4 API. Faza5 web/S3 i svi minimumi. Faza6 CelaSrbija pa Detalji. Faza7 automatizovanstart/README/noviklon/proba. Faza8 kapijaC/predaja. Ako vremecuri,nepreskakativerifikaciju. Testovi ovefaze nisu dokaz deploy-a,IAM-a,CORS-a ili browsera; ne menjamo te aplikativne delove sada.
GitHub: prvipushmain na privatan petronije19/ev-punjaci posle lične ghprijave; faza2 push/merge je odobren i izvršen krozPR1. Ne menjati globalni identitet. Pitanja su lokalni materijal za učenje29.12; radnegrane se commituju/pushuju nakon testova/tajni, main čeka proveru.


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

Faza6: all=true isključivo bez town; paginiran Scan malog nacionalnog keša, čuva i neindeksirane punjače. Town Query ostaje isti. Frontend rezultat i count iz punog niza. Svako proširenje zaseban PR u feature/stage-six.
