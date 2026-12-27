# Nezavisan pregled — status i prompt

Provereno po Petrovoj poruci: Claude je čitanjem pregledao towns.py i charger_data.py i predložio proveru compact detalja, Palilula API objašnjenje, bezbedan link i Zlatibor ograničenje. Novi sync/API još nisu nezavisno pregledani.

Prompt za pregled faza3/4, kad se završe:
```text
Pregledaj samo diff feature/sync-chargers prema main i feature/chargers-api prema feature/sync-chargers. Ne menjaj kod/testove. Pročitaj AGENTS, spec/plan/tasks, architecture, research i dokaze27.12, uključujući RED/GREEN i hash manifest. Ne otvaraj .env/.serverless niti lokalne dnevnike bez potrebe.
Proveri jedan compact=false zahtev/header/timeout, skip i zaštitu poznatihID, rawinvalid i targetdrop strogo>20%, deterministične duplikate, kompletanScan, upsertpredelete i vidljive delimične greške. Proveri scopeIAM obe role, concurrencyworkaround lokalnog CF-a i logove dva prava5min pokretanja/povratak60.
Za API proveri QueryTownIndex sve stranice, ne Scan; ulaz400/Palilula objašnjenje, unknown200/prazno, greške500 bez internals, Decimal/null/false/0, isti Beograd/Београд/Zemun, CORS samoS3origin/GET, ključ samo u sync. Proveri granicu između budućeg UI-ja i stvarno završenogAPI-ja. Ne traži promenu testova radi prolaza.
Vrati nalaze sa ozbiljnošću, file:line, reprodukcijom, uticajem i najmanjom ispravkom. Navedi precizan obim pročitanog/izvršenog. Ne tvrdi da je Petar proverio ove faze.
```
Gemini nije korišćen; ovaj prompt nije izvršen.
