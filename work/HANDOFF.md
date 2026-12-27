# Nastavak: ispravke rasporeda pre faze 6

Provereno: feature/topbar-layout, main 46dc89a (Playwright PR6 spojen).
Novi raspored: 188 Python + 46 Node + 62 Playwright prolaze, dokaz 114 exit=0.
Preostalo: sačekati Leaflet fade/autopan pre slika, ponoviti puni Playwright,
sačuvati desktop/telefon/popup, commit/push i odobreno spojiti UI PR u main.
Potom feature/stage-six integraciona grana; proširenja Cela Srbija, grupisanje,
detalji, svako posebna grana/PR sa RED/GREEN, merge samo u integracionu granu.
Fazu6 NE spajati u main. Docker ostaje pokrenut, raspored60min.
Testovi: bash scripts/e2e.sh; puna provera bash scripts/proveri.sh.
.env se ne čita. AI_USAGE i defense ostaju lokalni/ignorisani.
URL: http://ev-chargers-web-local.s3-website.localhost:4566/index.html?api=http%3A%2F%2Fc2705555.execute-api.localhost%3A4566

121 exit0: četiri ciljane browser provere/slike; popup se ne preklapa sa kontrolama. 120 prethodni pokušaj exit1 ostao sačuvan; CSS stacking pokušaj uklonjen i zamenjen javnim Leaflet padding/size opcijama. 122 puni64 Playwright + tajne i testhashes, rezultat proveriti pre commita. Python188/Node46 za ovaj produkcioni kod potvrđeni114 (od tada samo popup prostor).

122 exit0:64 browser testa, tajne i oba nova manifesta prolaze. Sledeći korak odobren commit/push/UI PR merge main, zatim feature/stage-six.
