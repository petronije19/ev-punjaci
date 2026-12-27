# Nezavisan pregled — faza 2 na kapiji B

**Provereno:** raniji Claude chat pregled dokumentacije/OCM merenja prijavio je Petar i prihvatio nalaze. Claude je pomogao i pri pripremi prvih ispitnih odgovora; oba obima su zabeležena. **Neprovereno:** nezavisan pregled ovog novog koda faze2 još nije obavljen.

Gotov prompt za Claude (bez.env ili.serverless):
```text
Uradi samo nezavisan pregled grane feature/town-normalization prema main; ne menjaj fajlove ili testove.
Pročitaj AGENTS.md, skill i njegove reference, docs/ZADATAK.md, work/spec.md, plan.md, tasks.md.
Pregledaj functions/towns.py, charger_data.py, town_reference.json, testove, Dockerfile/testrequirements,
Compose profil i .dockerignore, municipal-reference-review.md i municipal-remeasurement.md.
Proveri originalni RED36/GREEN37/hash36/38 i realni raniji snapshot40. Petar je potom odobrio samo formatiranje:
aktuelni testhash51, identičan AST50b, pun format-only diff57 i novi GREEN52b.131 test prolazi; očekivanja nisu menjana.
To nije dokaz sync-a/API-ja/UI-ja. Proveri i geography-limitations.md: Brestovac/Leskovac naspram najbližeg Doljevca,
bez izuzetka po punjaču i bez promene15km.
Posebno proveri izvore/obuhvat RZS/GeoNames,29 redova van RS izvoza, kanonizaciju naselja i5 niških opština,
Palilulu sa/bez koordinata,15km uključivu granicu i tekstualnu prednost, Decimal/None/false/0,
potpuniQuantity naspram NumberOfPoints i očuvanje detalja/izvornog teksta. Nema mreže ili baze u čistom converter-u.
Ne otvaraj .env/.serverless. Proveri da Docker build/test ne dobija ključ i da hash testova nije menjan.
Vrati nalaze sa ozbiljnošću,file:line,reprodukcijom,uticajem i najmanjom ispravkom; razdvoji blokere ove faze od kasnijih faza.
Ne tvrdi da si pregledao ili izvršio ono čemu nemaš pristup. Zabeleži precizan obim (ceo diff ili samo poslati fajlovi).
Ne odgovaraj na nova ispitna pitanja umesto Petra i ne odobravaj commit u njegovo ime.
```

Gemini nije korišćen. Ovaj prompt još nije izvršen u našem okruženju; Petar ga može poslati svom Claude chatu i vratiti nalaze.
