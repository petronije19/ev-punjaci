# Petrova provera faze 5

Prethodno: Petrov dokaz40 završava exit0; prijavio je Claude čitanje diff-a bez pokretanja.
Ispravke A i spajanje su bili unapred odobreni. Greška gh retarget-a ispravljena je kroz dodatni PR4
bez prepravljanja istorije; main bd5386f sadrži prethodne faze. Faza5 još nije spojena.

Puna adresa u tekućem emulatoru:
http://ev-chargers-web-local.s3-website.localhost:4566/index.html?api=http%3A%2F%2Fc2705555.execute-api.localhost%3A4566
Posle restarta adresu ispisuje ./bin/npm run url; stari API ID tada ne važi.

1. Otvori adresu: Grad je Beograd, „Rezultati za: Beograd“, „Prikazano 29 punjača“.
2. Upiši Zemun i pritisni Enter: isti 29 markera i naslov Beograd. Ponovi sa Београд.
3. Klikni zeleni marker: naziv, adresa, grad iz izvora, poštanski broj, priključci, mesta, verifikovan i ID.
4. Pretraži Inđija: jedan marker BIG Inđija Charge & GO. Otvori ga: grad iz izvora N/A,
   grad za pretragu „Inđija (određen po koordinatama)“, priključci2, mesta2, verifikovanNe.
5. Upiši Palilula: objašnjenje da postoji u Beogradu i Nišu, bez markera.
6. Upiši Nepostojeći grad: 0, poruka da nema rezultata.
7. Tab do polja/dugmeta/markera; Enter ili razmak na markeru otvara prozorčić.
8. Suzi prozor na telefon: polje i dugme dostupni, nema horizontalnog skrola; footer imaOCM/OSM/GeoNames.

Jedna komanda za automatsku proveru i sopstveni dokaz:
```sh
bash work/check-stage-five.sh
```
Očekivano188Python i46Node, svi hash-eviOK, pravaS3/API/CORS/browser provera i tajneOK,
trenutni raspored60min, završetakexit0. Skripta ispisuje putanju work/evidence/...-student-stage-five.txt.
Ne resetuje emulator ili tabelu. Browser test koristi postojeće razvojneChrome/Node alate bez novihdependencies.

| Provera | Agent | Petar |
|---|---|---|
| Unit/hash/MiniStack/browser |74exit0 | čeka novu proveru |
| Stvarni podaci/Enter/Space/N/A |71/78,29Beograd i1Inđija | čeka klikove |
| Računar/telefon |73stabilne slike pregledane | čeka |
| Startup dva puta |70/72exit0, isti postojeći emulator | čeka |
| Svež klon | još nije dokazan u ovoj reviziji | čeka |

Simulirani500 i sporiJSON provereni su browser71; to nisu tvrdnje o kvaru pravogservera.
Samostalni odgovori ne traže se sada; učenje29.12, lokalni defense.md.
