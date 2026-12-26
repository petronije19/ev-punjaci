# Priprema odbrane

Odgovore piše Petar svojim rečima. Još nema odgovora; nisu upisani u njegovo ime. Pre commita pitanja postavljati jedno po jedno i sačekati odgovor.

## Faze 0 i 1 — dva pitanja za sledeću kapiju B
1. Zašto otvaranje stranice ne treba da pozove Open Charge Map i koji put prolazi jedna pretraga grada?
Odgovor: čeka Petra. Mesta buduće implementacije: serverless.yml; functions/get_chargers.py; web/app.js.
2. Zašto samo .gitignore nije dovoljan dokaz da API ključ nikad nije ušao u repozitorijum?
Odgovor: čeka Petra. Provereno čitanjem: scripts/check-no-secrets.sh:7 proverava praćenje i ignorisanje, :19 fajlove, :21 indeks, :24 istoriju.

Kasnije teme: Query/Scan/GetItem, paginacija, Decimal, GSI bez grada, CORS i IAM razlika, raspored i idempotentnost, delimičan neuspeh sync-a, zastareli podaci, emulator naspram AWS-a i jedna stvarna pronađena greška. Proba 29.12: deset pitanja i dve male izmene bez AI pomoći.


## Aktuelna kapija B za prvi commit — čeka odgovore
1. Jedan red izvora ima poznat ID, ali neispravne koordinate. Kako ga obradiš, kako sprečavaš brisanje njegovog starog zapisa i koja dva odvojena20% uslova mogu da odbiju ceo uvoz pre upisa?
Odgovor Petra: čeka; AI ga ne upisuje u njegovo ime.
2. Korisnik unese „Zemun“, a izvorni Town jednog punjača glasi „Novi Beograd“. Koji grad koristimo za indeks i pretragu, šta stranica piše kao grad rezultata, a šta popup prikazuje? Gde se u ovom toku čuva API ključ?
Odgovor Petra: čeka; AI ga ne upisuje u njegovo ime.

Prvo pitanje je zamenjeno na Petrov zahtev zbog novog sync mehanizma; drugo je ostalo neizmenjeno. Nema odobrenja za commit u ovoj poruci.

## Odgovori za prvi commit — dostavio Petar uz Claude-ovu pomoć

1. Red sa poznatim ID-jem i neispravnim koordinatama preskačemo i upisujemo razlog u log. Njegov stari zapis ostaje, jer brišemo samo punjače čijih ID-jeva više uopšte nema u odgovoru izvora. Ceo uvoz odbijamo pre upisa u dva slučaja: ako je više od 20% primljenih redova neispravno, ili ako bi očekivani broj punjača bio više od 20% manji od broja koji je sada u tabeli. Tačno 20% još prolazi.

2. I „Zemun“ iz pretrage i „Novi Beograd“ iz izvora pretvaraju se u isti ključ „beograd“, koji koristimo za indeks i pretragu. Stranica piše „Rezultati za: Beograd“, a prozorčić prikazuje originalni grad „Novi Beograd“. API ključ stoji u .env na mom računaru i pri deploy-u ga dobija samo syncChargers. Ona ga šalje Open Charge Map-u u zaglavlju X-API-Key. Stranica i browser ga nikad ne dobijaju.

Ocena Codex-a: oba odgovora su tačna za odobreni plan. To nisu odgovori bez AI pomoći; Petar je to izričito naveo. Pitanja sledeće faze odgovara sam.
