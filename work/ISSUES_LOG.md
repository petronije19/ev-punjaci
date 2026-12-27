# Evidencija problema

## Sandbox nema Docker/DNS pristup (zaobiđeno za autorizovane komande)
Provereno: `docker info` prvo je prijavio permission denied za /var/run/docker.sock; git clone nije mogao da razreši github.com. Očekivano: čitanje servera i javni klon. Uzrok: ograničenje sandboxa potvrđeno uspehom istih radnji van njega. Rešenje: odobrene eskalacije pojedinačnih lokalnih Docker i javnih mrežnih komandi; nije menjano sistemsko podešavanje. Originalni izlazi sačuvani kao transkript u evidence/2026-12-26-11-initial-attempts.txt.

## Prvi setup delimično završen (zatvoreno)
Provereno: AI nije unapred predvideo read-only zaštitu `.agents` i `.git`. Kopija kursa i osnovnih pravila uspela je; `copytree` skill-a i `git init` nisu. Uzrok: sandbox zaštita tih direktorijuma, ne Linux dozvole celog foldera. Rešenje: nastavljen samo preostali setup iz /tmp skripte uz odobrenu eskalaciju; git main i oba skill foldera potvrđeni u naknadnoj proveri. Nema brisanja postojećih fajlova. Dokaz: evidence/2026-12-26-11-initial-attempts.txt i 12-setup-inventory.txt.

## Ključ još nije popunjen pri proveri (zatvoreno 26.12.2026)
Provereno: scripts/check-no-secrets.sh je dao exit=1 sa porukom da OCM_API_KEY nije popunjen, bez ispisa sadržaja. Dokaz: evidence/2026-12-26-07-secret-check.txt. Petar je potvrdio samostalan unos i uspešnu proveru. Agent je zatim ponovio skener: evidence/2026-12-26-17-secret-check-GREEN.txt, exit0. Stari neuspešni dokazi ostaju; nije pronađeno curenje.

## Postojeće npm ranjivosti (otvoreno)
Provereno: npm install prijavio 14 ranjivosti, 6 moderate, 3 high, 5 critical; evidence/2026-12-26-04-npm-install.txt. Uzrok i konkretna izloženost još nisu analizirani. Ne prihvatamo početnu README tvrdnju da su sve bezopasne. Nema upgrade-a, audit fix-a ili promene lock fajla. Dalje: precizan audit i procena stvarno izvršenih putanja pre javnog puštanja; verzije menjati samo uz odobrenje.

## GitHub CLI nedostaje (zatvoreno: Petar instalirao/prijavio, prvi push završen)
Provereno: gh nije pronađen u početnom terminalu. Git radi. Pre prvog push-a Petar instalira CLI i lično se prijavljuje. Za Ubuntu: `sudo apt update`, zatim `sudo apt install gh`, proveri `gh --version`, pa `gh auth login` i `gh auth status`. Izvor otvoren: https://github.com/cli/cli/blob/trunk/docs/install_linux.md (26.12.2026); lokalni `apt-cache policy gh` potvrdio je kandidata 2.46.0-4 iz resolute/universe (evidence/2026-12-26-13-final-local-checks.txt), instalacija nije izvršena. Ne tražimo token u razgovoru niti automatski menjamo sistem.

## Svežina i potpunost izvora (odluka razrešena; implementacija čeka)
Provereno čitanjem: PDF traži najnovije podatke; upsert sam ne uklanja nestale punjače. Neprovereno: pouzdan signal kompletnog OCM nacionalnog odgovora. Petar je odbio upsert zauvek i odobrio kontrolisano brisanje uz dve granice, zaštitu pada i logove. Izmerena ista 128 ID skupa za10000/20000 u evidence/18; dogovorena empirijska provera prolazi. Nije apsolutna garancija izvora. Važeća poslednja revizija zamenjuje runtime poređenje jednim zahtevom10000, koristi Scan broj bez state-a, pojedinačne greške/duplikate i upis→brisanje. Stvarna implementacija/testovi tek slede.


## Dopuna tasks nije eksplicitno navela oba limita (zatvoreno)
Provereno: završna provera pokrivenosti dokumentacije pala je jer tasks.md nije sadržao konkretan broj10000, iako je upućivao na merenje. Uzrok: izostavljen detalj iz spiska zadataka. Dodata su oba eksplicitna limita10000 i20000; ista neizmenjena proverna komanda zatim prolazi. Nije menjan očekivani uslov. Dokazi: evidence/2026-12-26-21-approved-docs-check.txt i 21b-approved-docs-check.txt. Ovo je kontrola dokumentacije, ne aplikativni TDD test.


## Scan broj posle delimičnog write/delete neuspeha (poznato ograničenje)
Provereno sintetičkim proračunom22:100starih+100novihupisanih,deletefailure→200, retry100 odbijen kao pad50%. Raniji last-success broj bi dozvolio retry. Primer je pokazan pre izmene, a traženi Scan mehanizam unet uz ograničenje i ručni oporavak u README. Nije izvršena aplikativna simulacija ni promena baze. Ne tvrditi da se svaki retry automatski oporavlja.

## Mala gradska lista ne daje administrativnu pripadnost (otvoreno ograničenje)
Izmereno70 kandidata i58 tekstualnih;30/58 se slaže,23 tekstualna naziva nisu u maloj listi. Zato tekst ima prednost, fallback je jasno označen sa source/distance, a maksimum15km sada je potvrđen i implementiran. Nova lista sedišta i15km merenje su dati na pregled; ovo nije dokaz stvarne geografske tačnosti. Ne menjati prag/listu da bi testovi ili stopa pokrivenosti izgledali bolje.


## Istraživački draft: Beograd/Palilula (zatvoreno pre testova)
Draft32 nije povezao zvaničniBeograd sa GeoNamesBelgrade; dodat eksplicitni potvrđeni capitalname alias. Draft33 nije koristio koordinate zaPalilulu;33b je razrešava i56/58 tekstova saglasno. Ovo su ispravke pre aplikativnih testova, ne menjanje očekivanja posleRED-a. Puni izlazi draftova ostali; poslednji podaci32c/33b koriste se u fazi2.

## Očekivani RED faze2 (zatvoreno implementacijom)
131 testa prikupljeno,123 fail/8 pass, zbog starter normalizacije i namerno praznih interfejsa bez implementacije; nema importgreške. Testovi napisani pre tih interfejsa. Posle implementacije131pass, isti hash-evi. RED36/GREEN37/hash36/38. Ovo je planirani TDD ciklus, ne neuspeh infrastrukture.


## Git whitespace check nad punim dokazima (očekivani nalaz, bez izmene dokaza)
Puni git diff--check prijavljuje trailing razmake koje Docker/pytest namerno ispisuju u sirovim evidence logovima. Ne trimujemo dokaze niti menjamo testove. Puni izlaz/exit2 sačuvan u44-raw-log-format-check; odvojeni check izvornog koda/dokumenata izuzima samo work/evidence i prolazi u44b-source-format-check. Ovo nije izmena aplikativnih očekivanja; source nema prijavljenih whitespace grešaka.


## Formatirani test hash-evi (odobrena promena)
Petar je izričito zatražio formatiranje, zbog čega bajtovskiSHA više nije stari36. Nije dozvoljeno stari hash predstavljati kao aktuelan. Sačuvan36/38 i novi51,istaAST50b,formatdiff57,131pass52b; manual/README/AGENTS ažurirani. Ekvivalencija očekivanja proverena bez promene vrednosti.

## AST izveštaj50 imao literalni završni backslash-n (ispravljeno bez gubitka sirovog zapisa)
Prvi JSON zapis nije bio validan zbog sufiksa, pa je sačuvan kao50-formatting-comparison-invalid-json.txt. Finalno stvarno ponovno poređenje svihfajlova dalo validan50b-final-formatting-comparison.json i exit0. Nema menjanja AST-a, aplikacije ili testova radi ovog ispravljenog dokaznog formata.
