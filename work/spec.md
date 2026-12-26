# Specifikacija — posle prihvaćenog Claude pregleda, 26.12.2026.

**Provereno iz Petrovih poruka:** plan i noreply adresa su potvrđeni; priključci su konačno potvrđeni kao zbir potpunih Quantity, inače N/A, uz odvojeni NumberOfPoints kao broj mesta. Petar je u Claude chat poslao spec/plan/tasks i OCM merenje, prihvatio nalaze i preneo pet izmena. Claude nije pregledao ceo repozitorijum. Ovo su kriterijumi buduće aplikacije; nema commita ni početka faze 2.

Problem: na mapi Srbije prikazati sačuvane punjače i pronaći ih po gradu. Obim: svi minimumi PDF-a, zatim proširenja redom **Bolji grad (faze 2/3, pre API-ja), Cela Srbija, Detalji punjača**. Nema pravog AWS-a, rezervacija, naplate ili obećanja trenutne raspoloživosti.

| Zahtev | Prihvatljivo ponašanje | Dokaz koji treba napraviti |
|---|---|---|
| Periodični uvoz | Jedan OCM zahtev za RS po osvežavanju, maxresults=10000; period 60 minuta, jednim SYNC_INTERVAL_MINUTES podešavanjem 5; početni invoke | Dva uzastopna automatska pokretanja pored početnog, vremena i brojevi u logu |
| Zaštite celog uvoza | HTTP/JSON/top-level schema greška, prazna lista, raw count>=10000, pad očekivanog konačnog broja >20% ili >20% neispravnih redova: nijedna promena tabele, log razloga | Handler test svake grane, granice 20/21 od100 i pad100→80/79 |
| Jedan loš red | Preskoči neispravan obavezan ID/koordinate i loguj indeks/poznat ID i razlog. Ako je ID poznat i već postoji, stari zapis ostaje | Jedan loš + dobri prolaze; stari poznati loš ID nije obrisan; nepoznat ID ne možemo povezati sa starim |
| Duplikati | Za svaki poznati ID biraj validan red pre nevalidnog; među validnima najnoviji validan UTC DateLastStatusUpdate, pa leksikografski najmanji kanonski JSON. Nepoznat datum je stariji od poznatog. Loguj sve duplikate | Isti rezultat za svaku permutaciju, poznat/nepoznat datum, isti datum/različit sadržaj |
| Broj i brisanje | Paginated Scan pre upisa daje stare ID-jeve i broj. Provera→svi upisi→brisanje starih ID-jeva odsutnih iz celog odgovora. Nema __sync_state__ stavke ni zasebnog broja poslednjeg uspeha | Neuspešan upis ne briše; prekid brisanja je vidljiva greška, bez lažne tvrdnje atomskosti |
| Lokalno čuvanje | Pretraga čita bazu i kada OCM posle prvog uvoza ne radi | Integraciona provera |
| Normalizacija i Beograd | Pismo/slova/razmaci/Unicode normalizovani jednom funkcijom za upis i pretragu; Inđija/Indjija/Indija/Инђија→indjija; svih17 beogradskih opština→beograd | Unit matrica, sve opštine oba pisma, pa API |
| Bolji grad: prednost teksta | Upotrebljiv tekst ima prednost čak i kada se ne slaže sa najbližim centrom ili nije na referentnoj listi | Test neslaganja i malog naselja van liste; bez prefiksa11 |
| Bolji grad: fallback | Kad tekst nedostaje/neupotrebljiv je, čista funkcija Haversine bira najbližu od51 zamrznute GeoNames RS tačke; predloženi maksimum20km, uključivo. Iznad maksimuma town ne postoji | Test blizu/tačno na granici/izvan, loše koordinate i determinističan tie-break po geonameId; prag još predlog, nije implementiran |
| Poreklo grada | Čuvati townRaw, kanonski town/townLabel, townSource=text/coordinates/unknown; za coordinates townDistanceKm. Nepoznat town se izostavlja iz GSI ključa | Converter i JSON testovi, bez praznog indeksnog ključa |
| UI grada | Na vrhu Grad + Pretraži; jasno „Rezultati za: Beograd“ posle unosa Zemun. Popup uvek ima izvorni grad ili N/A; za fallback dodaje „Grad za pretragu: X (određen po koordinatama)“ | Browser: tekstualni i koordinatni primer, daleki nepoznati primer |
| Mapa i popup | Markeri, naziv, adresa, izvorni grad i poštanski broj, broj priključaka, verifikacija i ID; textContent za tuđi tekst | Svih šest stavki, XSS tekst, N/A/false/0 |
| Priključci i mesta | Connections neprazan i svi Quantity celi nenegativni→zbir, inače N/A; NumberOfPoints odvojeno kao broj mesta; nema tihog fallback-a | Potpun/delimičan/prazan niz, null/0/false i različite vrednosti |
| Broj i poreklo podataka | Count isti kao broj markera; 0/1/više; OCM link u dnu, OSM atribucija i GeoNames atribucija/CC BY4.0 za koordinate | Browser i HTTP |
| Cela Srbija | all=true, sve Scan stranice, uključeni i poznati i nepoznati gradovi | Handler, lokalni API, mapa; all+town400 |
| Detalji | GetItem po ID-ju, konektori/snaga/cena iz lokalno sačuvanog izvora | Postojeći200/nepostojeći404/nevažeći400 i N/A |
| Isporuka | Jedna komanda, novi klon + sopstveni .env, start dvaput, README dovoljan, ključ van Git-a/koda/logova | Proba i secret-check; aplikativni suite tek u fazi2 |
| Predaja i odbrana | Mejl do30.12.2026.12h, link i samostalan rad; uživo istog dana na svom računaru, start od početka | KapijaC i proba29.12; vreme/učionica još nepoznati |

Upotrebljiv Town: string sa bar jednim slovom, trimovan dužine1–100, posle normalizacije nije prazan ili placeholder N/A/NA/unknown/nepoznato/none/null/-/?. Tekst van referentne liste i dalje je upotrebljiv. Nepoznato ne znači Beograd iz poštanskog prefiksa.

Poznat ID znači da se bez nagađanja kanonizuje u string pozitivnog celog ID-ja: pozitivan integer osim bool ili string ASCII cifara. Druge oblike odbiti/logovati; ne povezivati nepoznat ID sa proizvoljnim starim zapisom. Rastojanje koordinatnog Beograda meri se do izabrane referentne tačke opštine, koja se kanonizuje u Beograd, ne nužno do centra Beograda.

Definicije za zaštite: R=broj sirovih redova; B=broj nevalidnih redova pre deduplikacije; O=ID-jevi iz kompletnog Scan-a; S=svi poznati validni ID-jevi iz izvora, uključujući redove sa lošim drugim poljima; V=ID-jevi izabranih validnih redova. P=(S−V)∩O su zaštićeni stari zapisi. Očekivani konačni broj N=|V∪P|; odbiti ako B*5>R ili, za |O|>0, N*5<|O|*4. Ne brojati novi neispravan zapis kao postojeći punjač. Ako V nema nijednu stavku, odbiti. Brisanje je O−S, tek posle svih uspešnih upisa V.

API pretrage: `{chargers,count,town,townLabel}`; validan grad bez rezultata200/count0, nevažeći/prazan/>100 znakova400, greška baze500 bez detalja. HTTP timeout15s, sync60s/256MB, API10s/128MB kao početne vrednosti; dokazati merenjem. Stari spor odgovor ne prepisuje noviji; UI ima loading/empty/error/success, label i tastaturu.

**Provereno istraživanjem:** svih70 kandidata i svih58 poređenja su u [geography-measurement.md](geography-measurement.md), sa CSV/JSON dokazima. Predlog20km:57/70 dobija grad,13 ostaje nepoznato. Tekst i najbliži centar se slažu30/58; među35 tekstova na listi30/35. To nije mera stvarne geografske tačnosti niti administrativna granica. Izvor51 tačke: GeoNames cities15000, CC BY4.0, arhivski SHA256 u evidence/23-city-reference.json. Prag čeka Petrovu ocenu merenja.
Zvanične beogradske opštine: Barajevo, Voždovac, Vračar, Grocka, Zvezdara, Zemun, Lazarevac, Mladenovac, Novi Beograd, Obrenovac, Palilula, Rakovica, Savski venac, Sopot, Stari grad, Surčin, Čukarica; https://www.beograd.rs/lat/gradska-vlast/a88363/O-Gradskoj-vlasti.html (otvoreno26.12.2026).
