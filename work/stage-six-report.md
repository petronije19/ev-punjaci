# Faza 6: rezultat za Petrovu proveru

Provereno: gornja traka i Playwright su u main-u kroz PR6/7.
Cela Srbija (243ef11, PR8), grupisanje (40c2488, PR9) i detalji (476b188, PR10)
spojeni su samo u feature/stage-six. PR11 je otvoren, nije spojen u main:
https://github.com/petronije19/ev-punjaci/pull/11

Provereno: 207 Python i 49 Node testova u142; posle njih promenjen samo prostor za popup.
142 je imao jedan pad browser testa, sačuvan. Popravka143 prolazi36ciljanih;
144 prolazi svih80Playwright testova i stvarni API/IAM/S3/raspored/hash/tajne.
145 je trenutni test manifest,146 završno stanje aplikacije/PR-a.

**Ispravka dokaza:** MiniStack je postavljao PYTHONOPTIMIZE=2, pa su ranije assert
provere bile isključene.138/140/144 ponavljaju ih sa uključenim tvrdnjama;
141 dokazuje da probe sada odbija optimizovan režim. Stari logovi su sačuvani.
Unit, Node i browser testovi nisu bili pogođeni.

## Otvorite aplikaciju

http://ev-chargers-web-local.s3-website.localhost:4566/index.html?api=http%3A%2F%2Fc2705555.execute-api.localhost%3A4566

1. Pri otvaranju vidite Grad i Pretražite na vrhu, Beograd, tačan broj i mapu sa grupama. Podnožje je vidljivo.
2. Upišite Zemun, zatim Београд i „ BEOGRAD “; koristite dugme i Enter. Rezultati su Beograd sa istim skupom.
3. Kliknite Cela Srbija: naslov je Rezultati za: Cela Srbija, brojač odgovara svim sačuvanim punjačima, uključujući nepoznate gradove.
4. Kliknite krug sa brojem, nastavite približavanje do pojedinačnih markera. Brojač punjača ne postaje broj krugova. Kliknite marker: sva obavezna polja, N/A gde nedostaje, izvorni grad i oznaka koordinatnog grada kada je primenljivo.
5. Kliknite Više detalja: dijalog sa tipovima konektora, snagom, količinom, cenom i izvorom. Zatvorite dugmetom ili Escape. Duži sadržaj prozorčića/dijaloga može se pomerati.
6. Upišite Palilula: traži Beograd ili Niš. „Grad koji ne postoji“ daje0 i jasno objašnjenje.
7. Tab/Enter koristite za formu, grupu/marker i dijalog. Proverite Open Charge Map link u podnožju.

## Jedna komanda

```sh
bash scripts/proveri.sh
```

Čuva nov dokaz sa exit kodom u work/evidence. Ponovo postavlja lokalnu aplikaciju,
proverava sve testove i stvarne resurse. Na računar ne instalira Node/Python/browser.
Ne otvarajte niti šaljite .env; ključ ostaje lokalni.

## PDF i preostali posao

Puna tabela svake rečenice odeljaka2/3 i ostalih obaveza je u docs/ZADATAK.md.
Funkcionalni zahtevi i četiri odobrena proširenja provereni su na MiniStack-u.
Konačno prihvatanje jedne start skripte, README-a i probe iz svežeg klona ostaje
**nije završeno do faze7**. Pristup predavača privatnom repozitorijumu, predaja mejlom
sa linkom i napomenom o samostalnom radu, učenje i stvarna odbrana još nisu završeni.
Novi Claude pregled nije izvršen; gotov prompt je u work/review-prompts.md.

## Slike

Pre rasporeda:
`test-results/20261227-182656-240287366/visual-save-page-and-popup-review-images-{racunar,telefon}/{page,popup}.png`

Završne:
`test-results/20261227-233424-041876427/visual-save-page-and-popup-review-images-racunar/page.png`
`test-results/20261227-233424-041876427/visual-save-page-and-popup-review-images-telefon/page.png`
`test-results/20261227-233424-041876427/visual-save-page-and-popup-review-images-telefon/popup.png`

Pločice mape su namerno lokalna zamena u testovima, da se ne opterećuje OSM.
Slike, trace i HTML izveštaji ostaju lokalni, ignorisani. Stvarni browser koristi OSM.
Aplikacija i Docker ostaju pokrenuti; raspored60min, sync konkurentnost1 (144/146).
