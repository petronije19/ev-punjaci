# Zadaci — posle prihvaćenog delimičnog Claude pregleda

**Provereno:** plan, noreply i semantika priključaka potvrđeni su. Claude chat pregled obuhvatio je poslate spec/plan/tasks i OCM merenje, ne ceo repo. Petar sada traži samo dokumente i pripremu indeksa: bez commita i bez faze 2.

- [x] Priprema kursa, Git main, pravila/skill, Docker/npm i početni deploy | dokazi evidence/01–19; funkcionalna aplikacija nije gotova.
- [x] Petar potvrdio adresu, unos ključa, svoj secret-check i HTTP 200 | njegova poruka; agentov scanner17 i baseline19.
- [x] Kapija A i Quantity potvrđeni; pet novih izmena prihvaćeno posle Claude pregleda | spec/plan/architecture/research i docs/AI_USAGE.md.
- [x] Istraživačko poređenje limita 10000/20000: isti skup128 ID-jeva | evidence/18; ne ponavlja se u svakom sync-u.
- [x] Pokazati slabiji oporavak pre promene | evidence/22:100 starih+100 novih, retry sa100 blokiran kao pad50%; primer pokazan pre izmene.
- [x] Statika sa izvorom: GeoNames cities15000,51 RS tačka/47 kanonskih naziva, CC BY4.0, hash | evidence/23.
- [x] Izmeriti svih70 bez grada i svih58 sa tekstom | geography-measurement.md, evidence/24–25 JSON/CSV/izlazi; isti skup128 ID-jeva.
- [ ] Petar ocenjuje predlog granice20km posle pune tabele |57/70 dobija grad,13 ostaje nepoznato; poređenja10/15/20/25/30/40/50 već izmerena.
- [ ] Nova njegova provera pripreme/diff i dva odgovora | manual-checks.md i defense.md. Još ne praviti commit.
- [ ] Kasnije: test profil Python3.11 i pinovan pytest | tek posle nastavka i commita; potvrditi AGENTS TEST COMMAND, bez lažnog RED zbog importa.
- [ ] Faza2: prvo RED normalizacije | pismo/slova/razmaci/Unicodeč, None/tip/prazno, svih17 opština, četiri Inđija aliasa, drugi gradovi i Municipality; nema prefix11 pravila | potpuni RED, test hash, GREEN.
- [ ] Faza2: prvo RED geofunkcije | zamrznuta lista, Haversine, blizu/na granici/izvan, loše koordinate, tie po geonameId; tekst ima prednost i van liste | RED/hash/GREEN, granica tek po Petrovoj oceni.
- [ ] Faza2: prvo RED konverzije | ID/Decimal; townRaw/town/townLabel/townSource/distance; text/coordinates/unknown; potpun/delimičan/prazan Quantity; NumberOfPoints posebno; konektori/snaga/cena/provajder | RED/hash/GREEN.
- [ ] Faza3: jedan zahtev i obrada redova | HTTP/JSON/top-level/prazno/limit bez mutacije; jedan loš preskočen/logovan, poznat stariID zaštićen; duplikati validan→datum→lexJSON i isti izbor u permutacijama | handler RED/GREEN.
- [ ] Faza3: obe20% zaštite | B/R pre deduplikacije; O iz Scan-a, S poznati izvorniID, V validni izabrani, P=(S−V)∩O, N=|V∪P|. B*5>R ili N*5<|O|*4 odbija; 20/21od100,100→80/79 i prvi uvoz | RED/GREEN; bez validnih redova odbiti.
- [ ] Faza3: provera→upis→brisanje | paginirani Scan pre upisa, bez state/GetItem/PutItem; svi upisiV pre brisanjaO−S; write failure ne briše; partial delete prijavljuje grešku i može blokirati retry | RED/GREEN, MiniStack, IAM Scan+BatchWriteItem.
- [ ] Faza3: Bolji grad kroz stvarni uvoz pre API-ja | tekst, fallback, daleki unknown, poreklo i udaljenost u tabeli | integracija; istraživačka sonda nije implementacija.
- [ ] Faza3: raspored | jedno SYNC_INTERVAL_MINUTES podešavanje60/5, početni invoke plus dva uzastopna automatska; runtime i reservedConcurrency | deploy i logovi; još nije izvedeno.
- [ ] Faza4: API |400/0/paginacija/Decimal/500/CORS; Zemun=Beograd sa townLabel; townRaw i poreklo po stavci | RED/GREEN i lokalni HTTP.
- [ ] Faza5: UI/S3 | šest polja, originalni grad, oznaka koordinatnog grada, N/A, count, mesta posebno; textContent/stanja/spor odgovor/telefon/tastatura/label; OCM/OSM/GeoNames atribucija | browser i Petrova provera svih minimuma.
- [ ] Faza6: Cela Srbija posle Boljeg grada | Scan sve stranice, i unknown gradovi, all+town400, IAM/trajanje | RED/GREEN/integracija/mapa.
- [ ] Faza6: Detalji posle Cele Srbije | GetItem200/404/400, konektori/snaga/cena/N/A iz baze | RED/GREEN/HTTP/browser.
- [ ] Faza7: start/README/oporavak | preuslovi/greške/npmci/deploy→sync→upload→URL,60/5, novi klon/start dvaput; veliki stvarni pad i partial failure | izlazi i proba odbrane.
- [ ] Faza8: završna lista/tajne/pristup repou/kapijaC/mejl | stvarni dokazi, bez slanja pre odobrenja.

Svaka veća implementirana faza ima pregled sa tačno navedenim obimom, Petrovu proveru, dva pitanja i odobren commit. Nema novih produkcionih fajlova, aplikativnih testova ili runnera u ovom bloku; work/probes je samo istraživanje.
