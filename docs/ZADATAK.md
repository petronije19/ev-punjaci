# Zahtevi projekta: kontrolna lista

Izvor: `projekat.pdf` i mejl predavača. Ako se nešto razlikuje, važi PDF. Stavka se štikira tek kada postoji dokaz.

## Obavezno (uslov za položen predmet)

| | Zahtev | Kako se proverava | Dokaz |
|---|---|---|---|
| [x] | Aplikacija sama, u redovnim razmacima, preuzima punjače sa Open Charge Map | dva uzastopna automatska pokretanja u logu, bez ručnog poziva | evidence/2026-12-27-19,25: dva5min, zatim60 |
| [x] | Podaci se čuvaju kod nas; otvaranje stranice ne čeka preuzimanje | stranica radi i kad je izvor nedostupan, posle prvog preuzimanja | 27.12: browser71/78, S3 62, puni74; samo agentova provera |
| [ ] | Na vrhu su polje za grad i dugme za pretragu | pregled stranice | 27.12: browser71/78, S3 62, puni74; samo agentova provera |
| [x] | Prikazuju se samo punjači iz traženog grada | poređenje sa podacima u tabeli | 27.12: browser71/78, S3 62, puni74; samo agentova provera |
| [x] | Pretraga ne zavisi od velikih i malih slova | `beograd`, `BEOGRAD` | 27.12: browser71/78, S3 62, puni74; samo agentova provera |
| [x] | Pretraga ne zavisi od viška razmaka | `  Novi   Sad ` | 27.12: browser71/78, S3 62, puni74; samo agentova provera |
| [x] | Pretraga ne zavisi od pisma | `Beograd`, `Београд` daju isti broj | 27.12: browser71/78, S3 62, puni74; samo agentova provera |
| [x] | Neuredni podaci izvora ne kvare rezultat | testovi sa neurednim primerima | 27.12: browser71/78, S3 62, puni74; samo agentova provera |
| [x] | Punjači su markeri na mapi Srbije | pregled stranice | 27.12: browser71/78, S3 62, puni74; samo agentova provera |
| [x] | Prozorčić: naziv, adresa, grad i poštanski broj, broj priključaka, verifikovan, ID | klik na marker, svih šest stavki | 27.12: browser71/78, S3 62, puni74; samo agentova provera |
| [x] | Podatak koji nedostaje prikazan je jasno, npr. „N/A“ | punjač bez poštanskog broja i bez grada | 27.12: browser71/78, S3 62, puni74; samo agentova provera |
| [x] | Piše koliko je punjača prikazano, npr. „Prikazano 28 punjača“ | broj jednak broju iz odgovora servera; provera i za 0 i 1 | 27.12: browser71/78, S3 62, puni74; samo agentova provera |
| [x] | U dnu piše da su podaci sa Open Charge Map, uz link | klik na link | 27.12: browser71/78, S3 62, puni74; samo agentova provera |

## Realizacija

| | Zahtev | Kako se proverava | Dokaz |
|---|---|---|---|
| [x] | Radi lokalno, u okruženju sa vežbi | pokretanje na MiniStack-u | 27.12: browser71/78, S3 62, puni74; samo agentova provera |
| [ ] | Jedna skripta postavlja i pokreće sve, uključujući stranicu, bez ručnog kopiranja | novi klon u praznom folderu, dva puta zaredom | 87/88/89: svež klon a91de72, pokreni.sh dvaput, čist Git |
| [ ] | README opisuje pokretanje korak po korak | neko prati samo README | 27.12: browser71/78, S3 62, puni74; samo agentova provera |
| [x] | Svako koristi svoj API ključ, a ključ nije u kodu ni u repozitorijumu | `bash scripts/check-no-secrets.sh` | 27.12: browser71/78, S3 62, puni74; samo agentova provera |

## Proširenja (preporuka: bar dva)

Izbor se upisuje posle odobrenog plana. Svako proširenje dobija svoje redove za proveru.

| | Proširenje | Šta tačno radi | Dokaz |
|---|---|---|---|
| [x] | Bolji grad (odobreno, faze 2/3 pre API-ja) | Tekst ima prednost; geofallback sa pragom i townSource; jasno poreklo u popup-u | 27.12: browser71/78, S3 62, puni74; samo agentova provera |
| [ ] | Cela Srbija (odobreno 26.12.2026) | Scan sa svim stranicama, i punjači bez određenog grada uključeni | |
| [ ] | Detalji punjača (odobreno 26.12.2026) | GetItem po ID-ju, konektori, snaga, cena i N/A | |

Ideje iz zadatka: bolji grad, grupisanje markera, boja markera sa legendom, cela Srbija, punjači u blizini, ručno
osvežavanje, filteri, lista gradova, detalji punjača. Dozvoljene su i sopstvene ideje.

## Predaja: mejl predavačima do 30. 12. 2026. u 12 časova

- [ ] link ka repozitorijumu, proveren iz privatnog prozora browsera
- [ ] piše da li je rad samostalan ili u paru; ako je u paru, imena oba studenta
- [ ] kod se posle mejla može menjati najkasnije do početka odbrane

## Odbrana: 30. 12. 2026, uživo na fakultetu

- [ ] vreme i učionica (biće objavljeni naknadno)
- [ ] projekat se pokreće od početka na sopstvenom računaru; proba je uspela
- [ ] ako je rad u paru, prisutna su oba studenta
- [ ] svaki deo koda student ume da objasni bez pomoći

## Dodatni prihvaćeni kriterijumi — Petrova dopuna 26.12.2026.

- [ ] Brisanje nestalih tek posle potvrđenog potpunog uvoza; jedno preuzimanje10000; zaštite za neuspeh, prazno, limit, pad >20% prema Scan-u i >20% loših redova; logovi i testovi.
- [ ] Svih 17 beogradskih opština pretražuje Beograd; stranica navodi kanonski grad, popup izvorni.
- [ ] Inđija/Indjija/Indija/Инђија isti rezultat; nema Beograda iz samog prefiksa 11.
- [ ] Jedno podešavanje menja 60 na 5 minuta; dva uzastopna automatska poziva sa dokazom.
- [ ] Potvrđena semantika implementirana: potpun Quantity zbir iliN/A, NumberOfPoints zaseban broj mesta.

Redosled odobrenih proširenja: Bolji grad (faze2/3), Cela Srbija, Detalji. Najveća koordinatna udaljenost15km je odobrena i proverena za čistu funkciju; primena kroz sync/UI tek sledi.

Faza5: svi funkcionalni minimumi provereni u Chrome-u i na MiniStack-u. Jedna start skripta pokrenuta je dva puta (70/72); svež klon je potom prošao oba pokretanja (87/88) sa čistim Git stanjem (89). Petrova provera nove stranice još nije dostavljena. Dokazi browser71 i slike73; primer stvarnog popup-a78. Faze6–8/predaja nisu urađene.

Konačna agentova provera90 prolazi:188Python/46Node, praviS3/API/CORS, stvarni Chrome pokrenut iz same provere, oba keyboard puta i stabilne slike. MiniStack ostaje na60min; student fazu5 još nije proverio. Prvi klon u sandbox/tmp82 nije prošao jer Docker nije video njegove fajlove (85/86); taj neuspeh ostaje, uspešni87/88 su iz svežeg klona u Docker-vidljivom, ignorisanom folderu.

## Važeća dopuna: doslovni PDF audit pre faze6
PDF odeljci2/3 ponovo pročitani, izvod evidence97. Prethodni bočni raspored nije doslovno ispunio
„na vrhu stranice“; ova stavka je otvorena do nove topbar grane i Playwright dokaza.
Start/README su preliminarno provereni, ali status je nije završeno do7 poPetrovomnalogu.
Sledi tabela po svakoj rečenici, sa konkretnim code/page/test/evidence/status, bez zaključivanja iz plana.
