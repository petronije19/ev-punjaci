# Ograničenje: najbliže sedište nije administrativna pripadnost

**Provereno:** Haversine algoritam bira najbližu referentnu tačku; ne proverava granice opština. Podatak townSource=coordinates je procena za pretragu, a ne potvrđena opština. Prag ostaje15km i nema izuzetaka po ID-ju ili nazivu punjača.

## Ledi MS Brestovac — ID264470
U ranije sačuvanom OCM snimku nema Town, a koordinate su43.14957069868689,21.88955865989203. Isti nepromenjen algoritam bira Doljevac na7,110036km; centar Leskovca udaljen je17,462212km. Dokaz: evidence/2026-12-26-53-brestovac-limitation.txt.

**Provereno iz zvaničnih dokumenata otvorenih26.12.2026:**
- [Uprava za agrarna plaćanja, lista naseljenih mesta, strana8](https://uap.gov.rs/wp-content/uploads/2020/05/prilog-2-lista-nas.-mesta.pdf) navodi opštinu70726 Leskovac-grad i naselje723738 Brestovac.
- [Putevi Srbije, dokument za deonicu Brestovac–Doljevac, strana29](https://www.putevi-srbije.rs/images/pdf/investicije/20201201-IA1-BREST-DOLJ-EMP-SRP-Draft.pdf) iz2020. izričito opisuje Brestovac kao naseljeno mesto grada Leskovca.

Dakle, za naselje Brestovac pripadnost Leskovcu ima zvaničnu potporu i najbliže sedište Doljevac nije zamena za tu informaciju. **Neprovereno:** tačna administrativna pripadnost samih koordinata punjača bez pouzdanog geometrijskog sloja granica. Sam naziv punjača nije dokaz da je tačka unutar naselja.

Algoritam,statička lista i15km nisu promenjeni. Ne dodaje se `if chargerId==264470` niti alias izveden iz naziva punjača. Poverenje koordinatnom gradu mora biti vidljivo ograničeno, a originalni tekst ima prednost kada postoji. Eventualna buduća provera granicama bila bi posebno istraživanje i plan, ne skrivena izmena ovog kriterijuma.
