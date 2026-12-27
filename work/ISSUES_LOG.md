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


## 2026-12-27 — stvarna dopuna i promena toka
Petarovi odgovori za Palilulu i nepotpunQuantity su materijal za učenje, nisu samostalni odgovori. Kod ih potvrđuje; False/None su vrednosti konvertera, Ne/N/A buduće stranice. Dokazi55/56 imaju exit0; commit5dc11ed i PR1 su napravljeni i spojeni uz izričitu dozvolu. Učenje je29.12, pitanja ne blokiraju rad. Dnevnici su ignorisani i uklonjeni iz praćenja bez prepravljanja istorije.
Greška tokom checkout stare main grane: Git je privremeno uklonio lokalne dnevnike. Vraćeni su prethodni staged sadržaji iz lokalnih Git blobova (AI_USAGE f6037d2, defense586c39d), uz ovu dopunu o stvarnim novim događajima. Pre narednog prelaska grana čuva se lokalna rezervna kopija.
Petar je prijavio da je Claude čitanjem pregledao towns.py i charger_data.py: struktura dobra, detalji compact formata zahtevaju proveru. Nije pregledao budući sync/API kod niti je prijavljeno izvršavanje testova. Codex je napisao testove sync-a pre implementacije (RED02, GREEN03), skriptom izmerio compact format (prvo syntaxerror04, ispravljeno04b). Compact=false128/128 nazivi konektora i izvora,123 ima neku snagu/122 sve snage, istiID/grad/Quantity kao compact=true. Izabran jedan zahtevfalse, bez novog paketa. MiniStack je bio ugašen, pokrenut i deploy05 uspeo; početni sync06 upisao128 bezgreške. Ovo nisu Petrove provere.

## MiniStack CF konkurentnost i logovanje — zatvoreno
07: deklarisanoreservedConcurrency1, get_function_concurrency prazno; direktniput/get vraća1. Wrapper posle svakog deploy-a primenjuje/proverava samo taj lokalni parametar, dokaz12/15. Nije menjana biblioteka niti praviAWS. INFO bez stdout handlera nije bio u CloudWatch-u; stdoutRED09 potvrđuje, ispravljeno explicitStreamHandler, GREEN18 i runtime15 potvrđuju. Novi testovi dodati za ovu regresiju, očekivanja nisu menjana.

## Dopunsko poređenje kompaktnih adresa — zatvoreno
Merni23 je pogrešno pretpostavio identičnu strukturu kompletnog AddressInfo objekta izmeđucompact formata; assert je pao. To nije bio aplikativni test, niti nalaz promene grada/Quantity. Dopunjen merni23b posebno poredi Town/Latitude/Longitude/Postcode/Title/AddressLine1, Quantity po svakom priključku, NumberOfPoints i verifikaciju: sve isto. Celokupna proširena struktura se ne smatra jednakom. Izvorni23 ostaje sa exit1; unit testovi/očekivanja nisu menjani.

## Greška ciljne grane pri spajanju — zatvoreno
Stariji gh pr edit 3 --base main nije uspeo zbog uklonjenog GraphQL Projects classic polja.
Naredna komanda ipak je izvršena i PR3 spojila u prethodni feature/sync-chargers cilj.
To je greška u redosledu komandi agenta: mutacije nisu bile zaustavljene na prvom neuspehu.
PR2 je ispravno prethodno spojen u main. Ispravka: dodatni PR4 prenosi isti već odobren kod
iz feature/sync-chargers u main, bez menjanja istorije. Main bd5386f sadrži i PR2 i PR3/ispravke A.
Faza5 feature/charger-map je fast-forwardovana na taj main pre bilo kakvog svog koda.
Buduće povezane Git mutacije moraju stati na prvom neuspehu; retarget koristiti REST PATCH.

## S3 root i tastaturni marker — zatvoreno
63 Chrome na bucketroot saapi parametrom je dobioXMLListBucketResult, neHTML.62je proverioobjekte, neindexroot; nije bio dokaz pune početneadrese.65URLregresija prvo pada,66prolazi uzindex.html;71stvarniBrowserpotvrđuje. Ne tvrdimo daMiniStackprovodi punu AWS autorizaciju zato štoGetObjectpolicy postoji.
67proveraInputkeydown/upEnter nafokusiranomLeafletmarkeru nije otvorilapopup. Izričitkeydown zaEnter/Space uzpreventDefault/marker.openPopup popravlja browserputanju bez menjanjatesta. Browserhash69 isti,71prolazi.
Prvi screenshotovi71 uhvatili zoom animaciju: sačuvani su, a posebanvizuelnicapture73čeka stabilnu mapu. Unit/browsertestovi nisu menjani radi prolaza; dodatno slikanje nije povećavalo njihovtimeout.

Dodatna provera75 nije prošla: polje je sadržalo Inđija, ali poslati Enterkeydown/up nije izazvao submit i ostao je Beograd. Time je pronađena slabost ranije provere aliasa: isti rezultat nije dokaz da se zahtev stvarno poslao. App sada izričito radi requestSubmit naEnter uzpreventDefault i !isComposing; ne menja se očekivani grad niti test76hash. Ista75provera u78 prolazi: stvarni Inđija rezultat1, N/A izvor, označene koordinate,2priključka/2mesta/Ne, SpaceotvaraPopup. Puni79 ponovo prolazi188/46. Kompletni privremeni checker sada obavezno uključuje i ovu proveru različitog grada. Ranije reference na75kaoprošao popup ispravljene su na78.

## Fresh-clone provera — stvarni završetak
Prvi pokušaj82 (ime planiranoGREEN, stvarni izlazexit1 sačuvan) nije mogao npmci jer je Docker dobio prazan bind izsandbox/tmp. Lockfile je zaista trackovan; nije zamenjen npmci/nova verzija. Probe85iztmpvraća[],86izprojekta vidi fajl. Dodato ignorisanje work/.local, tu je kloniran privatniGitHub feature/charger-map a91de72, ključ kopiran samo uignorisan.env bezispisa.87i88kompletanstartobaexit0,89HEADa91de72ičistGit. Trap uklonio ceo privremeni klon i kopiju ključa. Završni90 proverava188Python/46Node, praviMiniStack/API/S3/CORS i samostalno pokrenuti Chrome, oba browsertesta i stabilne slike;exit0. Student ovo nije proverio, ne predstavljati kao njegovrezultat. Faza7 ostaje završni rehearsal/trajnichecker nakonproširenja; faza5neideumain.

## Popup layer on mobile
Provereno: 119 RED reproduces zoom controls covering the popup heading; popup pane700 below controls800. CSS popup pane850, regression checks elementFromPoint at the title. Targeted screenshot waits fade/autopan, not a fixed delay. 120 records final result.

120 exit1: pokušaj popup z-index850 nije pomogao jer Leaflet map-pane pravi roditeljski stacking context. Prethodna pretpostavka da je CSS sloj dovoljan nije potvrđena. Uklonjen taj pokušaj; rezervisan prostor za zoom pomoću autoPanPaddingTopLeft i odgovarajuće maksimalne širine/visine. Test119 ostao identičan. 121 ciljana provera/slike.

131: klaster prelazi uz map zoom animaciju privremeno predstavljali stare i noveID istovremeno; fade starog popup-a ostavljao2article, a izbor samo vidljivog pojedinačnog markera nije radio kad su svi grupisani. Produkcija isključuje zoom/fade/marker animacije, testovi otvaraju isti APIID kroz grupu. Podaci/očekivaniID ostali isti;132 ciljani dokaz.

## Ispravka runtime dokaza
137 otkrio da MiniStack kontejner postavlja PYTHONOPTIMIZE=2: HTTP404 se ispisao ali assert nije izvršen i exit bio0. Agent ranije nije proverio Python režim; raniji runtime probe exit0 nije dokaz izvršenih assert-a. Unit testovi su u posebnom Python test kontejneru, browser/Node nisu pogođeni. Dodata rana if not __debug__ zaštita svim probe skriptama i PYTHONOPTIMIZE=0 u trajni proveri.sh.137b stvarni API RED,138 ponavlja prethodne runtime provere sa uključenim tvrdnjama. Stari logovi ostali nepromenjeni.

142 exit1:207Python/49Node i79/80browser. Telefon, kontrolisana3poklopljenaID: posle prethodnihpopupova marker903 prekriven Leaflet atribucijom; trace čuva intercepts pointer events. Donji autopan prostor nije pokrivao visinu drugih spiderfy markera. Zadržan levi prostorza zoom, smanjen nepotreban gornji, donji povećan130 i contentmaxHeight smanjen da obe margine stanu. Isti klaster test129hash, nema promeneočekivanja.143ciljani prolaz sledi.
