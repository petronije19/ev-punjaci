# Stvarna upotreba AI alata

**Važeće stanje:** Petar je potvrdio plan, GitHub noreply adresu i semantiku priključaka. Claude je u chatu pregledao poslate spec/plan/tasks i OCM merenje; nije video ceo repozitorijum. Petar je prihvatio nalaze i preneo konkretne izmene. Nema commita ni početka faze2.
Dozvola za AI: Petrova izričita izjava26.12.2026. da su predavači to dozvolili na predavanju; ne pripisujemo to PDF-u, koji ćuti o AI-ju.

## Faza0 — priprema
- Alat: Codex, terminal/Git/Docker; web za izvore. Najvažniji prompt: „Raspakuj zip u privremeni folder van projekta“, „Ne pokreći instaliraj.sh“ i „API ključ ... upisujem sam“.
- AI je pročitao paket/PDF, pripremio kurs, pravila i oba skill-a, Git main i lokalni identitet, .env iz šablona bez otvaranja sadržaja agentu, instalaciju postojećih paketa i početni lokalni deploy. Nije implementirao aplikaciju.
- Petar je stvarno proverio: samostalan rad, Docker/Compose, lični unos ključa, uspešan secret-check i svoj OCM HTTP200, noreply adresu147427595+petronije19@users.noreply.github.com u GitHub podešavanjima. Njegova nova proverna komanda/diff/StackDeck i odgovori još nisu prijavljeni.
- Greške AI-ja: početni setup nije predvideo sandbox zaštitu .agents/.git i delimično je stao; nastavljeno uskom eskalacijom. DNS/Docker sandbox pokušaji nisu uspeli, isti autorizovani koraci van sandboxa jesu. Prvi secret-check nije prošao zbog tada nepopunjenog ključa; kasnije je prošao. Neuspešni dokazi nisu obrisani.
- Dokazi: work/evidence/01–19, puni nazivi sa datumom. Proverne skripte interno učitavaju ključ, bez ispisa u procesne argumente, izlaz ili kontekst agenta.

## Faza1 — istraživanje i odobrenje
- Alat: Codex, web i terminal; zvanična dokumentacija i kurs. Najvažniji prompt: „Ne piši kod aplikacije dok ne odobrim plan“ i „Stani na kapiji A“.
- AI je predložio stek, normalizaciju, Query/paginaciju, raspored60/5 i proširenja. Plan je Petar odobrio uz dopune; ovo više nije stanje neodobrenog plana. Zahtevao je svih17 opština, Indija alias, merenja i brisanje nestalih umesto trajnog upsert-a.
- Izvršeno: dva OCM limita10000/20000 dala su isti128ID skup. Quantity potpun122, NumberOfPoints128, razlika41/122, bez grada70, Town sađ/ђ0. Priključci su sada konačno potvrđeni: potpun zbir Quantity iliN/A, NumberOfPoints posebno kao broj mesta.
- Greške/odbačeni predlozi AI-ja: trajni upsert i razdvajanje Indija/Indjija odbijeni su i zamenjeni; u tasks je bio izostavljen eksplicitni broj limita, dokument ispravljen bez izmene iste proverne komande (evidence/21 i21b). Nisu menjani aplikativni testovi, jer još ne postoje.

## Delimičan nezavisan pregled — Claude chat, prema Petrovoj potvrdi
- Alat i stvarni obim: Petar je Claude-u u chatu poslao spec, plan, zadatke i OCM merenje. Claude nije video ceo repozitorijum. Codex nije pozvao Claude CLI niti dobio originalni transkript; beležimo samo ono što je Petar preneo, bez izmišljanja najvažnijeg prompta. Tačan Claude prompt nije dostavljen.
- Nalazi/predlozi prema prenetom sažetku: sa70/128 nedostajućih gradova Bolji grad treba raditi ranije; dva zahteva u svakom sync-u su nepotrebna posle inicijalnog merenja; pojedinačni loši/dupli redovi treba da se obrade umesto odbijanja celog uvoza; posebni state zapis i njegove dozvole mogu da se uklone uz Scan broj. Petar je izričito prihvatio ovih pet izmena, uključujući konačnu semantiku priključaka, i zadao redosled Bolji grad→Cela Srbija→Detalji. Ovo je sažetak njegovog izveštaja, ne doslovan Claude citat.
- Najvažniji novi prompt Petru→Codex: „Prihvatam njegove nalaze. Pre prvog commita unesi ove izmene ...“ i „ako ... pogoršava, pokaži mi primer pre izmene“.
- Codex je pre izmene pokazao sintetički primer:100 starih+100 novih, delete zakaže→200; retry100 blokira Scan zaštita50%, a stari uspešni broj100 ne bi. Dokaz22; nije izazvan kvar baze. Slabiji oporavak je otvoreno unet uz traženo uklanjanje state-a i ručni postupak u README-u.
- Dalje stvarno urađeno: jedan novi OCM zahtev10000, isti128ID skup; GeoNames statička lista51RS tačke sa izvorom/CC BY4.0; svih70 kandidata i58 poređenja teksta. Predlog20km tek posle tabele:57 dodeljenih/13 nepoznatih; slaganje30/58, odnosno30/35 među nazivima na listi. To nije validirana geografska tačnost i tekst uvek ima prednost. Samo istraživanje u work/probes, bez produkcione geofunkcije ili testova faze2.
- Šta Petar još nije proverio/odobrio: novi geografski prag20km, poslednji diff/baseline i dva odgovora. Nema pristanka za commit ili fazu2; izričito je tražio da se sada ne rade. Gemini nije korišćen.

## Ispravke zastarelih tvrdnji
Uklonjene su tekuće tvrdnje da plan/noreply/Quantity nisu potvrđeni i da Claude pregled nije obavljen. Umesto njih stoje potvrde i precizan ograničen obim pregleda. Stara pravila o uvek nepoznatom gradu bez teksta, uslovnom Boljem gradu, dva runtime preuzimanja i posebnom uspešnom broju zamenjena su važećim zahtevima. Istorijski evidence fajlovi ostaju neizmenjeni; raniji neuspesi ne predstavljaju sadašnje stanje.

Faze2–8 nisu započete; beleške o implementaciji dodaju se tek kada se stvarno dogodi.

## Prvi commit — odgovori pripremljeni uz Claude-a
Petar je dostavio oba odgovora i izričito naveo da ih je pripremio uz Claude-ovu pomoć. Tačan prompt Claude-u nije dostavljen. Odgovori su preneti u work/defense.md bez predstavljanja kao samostalno odgovaranje; Codex ih je ocenio kao tačne za plan. Student baseline30 stvarno postoji i sadrži exit=0. Petar je odobrio prvi commit i prihvatio ograničenje delimičnog brisanja/ručni oporavak. Nova faza2 je odobrena na posebnoj grani, uz prethodno istraživanje opštinskih sedišta i prag15km; njena merenja i testovi tek slede.
