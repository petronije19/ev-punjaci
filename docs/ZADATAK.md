# Zahtevi projekta: kontrolna lista

Izvor: `projekat.pdf` i mejl predavača. Ako se nešto razlikuje, važi PDF. Stavka se štikira tek kada postoji dokaz.

## Obavezno (uslov za položen predmet)

| | Zahtev | Kako se proverava | Dokaz |
|---|---|---|---|
| [x] | Aplikacija sama, u redovnim razmacima, preuzima punjače sa Open Charge Map | dva uzastopna automatska pokretanja u logu, bez ručnog poziva | evidence/2026-12-27-19,25: dva5min, zatim60 |
| [ ] | Podaci se čuvaju kod nas; otvaranje stranice ne čeka preuzimanje | stranica radi i kad je izvor nedostupan, posle prvog preuzimanja | |
| [ ] | Na vrhu su polje za grad i dugme za pretragu | pregled stranice | |
| [ ] | Prikazuju se samo punjači iz traženog grada | poređenje sa podacima u tabeli | |
| [ ] | Pretraga ne zavisi od velikih i malih slova | `beograd`, `BEOGRAD` | |
| [ ] | Pretraga ne zavisi od viška razmaka | `  Novi   Sad ` | |
| [ ] | Pretraga ne zavisi od pisma | `Beograd`, `Београд` daju isti broj | |
| [ ] | Neuredni podaci izvora ne kvare rezultat | testovi sa neurednim primerima | |
| [ ] | Punjači su markeri na mapi Srbije | pregled stranice | |
| [ ] | Prozorčić: naziv, adresa, grad i poštanski broj, broj priključaka, verifikovan, ID | klik na marker, svih šest stavki | |
| [ ] | Podatak koji nedostaje prikazan je jasno, npr. „N/A“ | punjač bez poštanskog broja i bez grada | |
| [ ] | Piše koliko je punjača prikazano, npr. „Prikazano 28 punjača“ | broj jednak broju iz odgovora servera; provera i za 0 i 1 | |
| [ ] | U dnu piše da su podaci sa Open Charge Map, uz link | klik na link | |

## Realizacija

| | Zahtev | Kako se proverava | Dokaz |
|---|---|---|---|
| [ ] | Radi lokalno, u okruženju sa vežbi | pokretanje na MiniStack-u | |
| [ ] | Jedna skripta postavlja i pokreće sve, uključujući stranicu, bez ručnog kopiranja | novi klon u praznom folderu, dva puta zaredom | |
| [ ] | README opisuje pokretanje korak po korak | neko prati samo README | |
| [ ] | Svako koristi svoj API ključ, a ključ nije u kodu ni u repozitorijumu | `bash scripts/check-no-secrets.sh` | |

## Proširenja (preporuka: bar dva)

Izbor se upisuje posle odobrenog plana. Svako proširenje dobija svoje redove za proveru.

| | Proširenje | Šta tačno radi | Dokaz |
|---|---|---|---|
| [ ] | Bolji grad (odobreno, faze 2/3 pre API-ja) | Tekst ima prednost; geofallback sa pragom i townSource; jasno poreklo u popup-u | |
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
