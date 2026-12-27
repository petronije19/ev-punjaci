# Faze 3 i 4: čeka se Petrova provera

Provereno 27.12: faza 2 je spojena kroz PR #1 nakon dokaza 55/56 sa exit=0.
Main je na 6dcb6ea. Faza 3 je commit 53ceaa3 na feature/sync-chargers, PR #2 prema main.
Faza 4 je na zasebnoj feature/chargers-api, zasnovanoj na grani faze 3.
Njen PR poredi se sa feature/sync-chargers. Oba nova PR-a ostaju nespojena do Petrove provere.

Faza 3: 153 unit testa prolaze (18), RED 02/09, aktuelni hash 17.
Jedan OCM zahtev sa compact=false i maxresults=10000 popunio je 128 punjača:
57 gradova iz teksta, 69 iz koordinata, 2 nepoznata. Merenja 04b/21/23b proveravaju detalje,
iste gradove i Quantity svakog priključka; nema nove biblioteke. Stvarni DynamoDB test 13 proverava
zaštite i brisanje, 22 paginaciju. Dva automatska poziva u 19 završena su u 15:45:50.079 i
15:50:50.099 UTC, razmak 300,02 s, oba sa 128 punjača. Dokazi 24/25 potvrđuju povratak na 60 minuta.
MiniStack CloudFormation nije primenio konkurentnost 1: bin/npm je sada postavlja i proverava posle deploy-a.
Eksplicitan stdout logger čuva INFO poruke u CloudWatch-u ovog emulatora.

Faza 4: 25 novih testova prvo pada u 28, zatim svih 178 prolazi u 29; hash 27 je isti.
Query čita sve stranice TownIndex-a. Palilula daje jasnu poruku 400; nepoznat grad 200 i count=0;
greške baze daju 500 bez internih detalja. Stvarni HTTP dokaz 34: Beograd/Београд/Zemun daju
istih 29 ID-jeva, potvrđenih i potpunim Scan-om tabele sa 128 zapisa.
CORS dozvoljava GET samo sa našeg budućeg S3 porekla; tuđem poreklu ne vraća dozvolu, preflight je 204.
Produkcioni Query pomoćnik pročitao je svih 3.000 probnih zapisa (32). Probna tabela je uklonjena.
Role (33): sync samo Scan/BatchWriteItem na tabeli, reader samo Query na TownIndex; ključ ima samo sync.
To su dokazi MiniStack-a i postavljenih politika, ne test potpune AWS IAM izolacije.

Za Petra: bash scripts/check-stages-three-four.sh. Agentov dokaz 35 ima exit=0.
Sačuvati sopstvenu proveru kao 40-student-stages-three-four.txt; ona još nije dostavljena.
Pitanja, objašnjenja i mesta u kodu ostaju u lokalnom work/defense.md za učenje 29.12.
Oba lokalna dnevnika su ignorisana i nepraćena; pre prelaska preko istorijskih grana sačuvati kopiju.
Raniji checkout je privremeno uklonio dnevnike: vraćeni su prethodni staged sadržaji iz blobova,
a novi događaji ponovo zabeleženi. Rezervna kopija je u /tmp/ev-local-journals. Istorija nije prepravljana.

Stati posle faze 4. Mapa, S3, provera browsera, sva proširenja, jedna start komanda i novi klon još slede.
Za fazu 5: tražiti Beograd/Niš kada korisnik unese samo Palilula; provider URL pretvarati u link samo
za http:// ili https://; koristiti textContent i označiti koordinatno procenjen grad.
Tekst Zlatibor može dati drugačiji grad od obližnjeg fallback-a Čajetina; prag 15 km ostaje, bez ID izuzetaka.
Claude je po Petrovoj prijavi čitao towns.py/charger_data.py i ranije dokumente/merenja, ne nove handlere.
Gotov prompt za pregled je u work/review-prompts.md. Ne izmišljati pregled ili Petrovu proveru.
